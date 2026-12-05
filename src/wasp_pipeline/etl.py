import hashlib
import json
import time
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from src.wasp_ingestion.contracts import build_validator
from src.wasp_pipeline.quality import run_quality_checks
from src.wasp_pipeline.storage import read_json, read_jsonl, write_json, write_jsonl


SILVER_SOURCE_FIELDS = frozenset(
    {"event_id", "event_ts", "facility_id", "line_id", "machine_id", "event_type", "sku_id", "units", "status"}
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as infile:
        for chunk in iter(lambda: infile.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _iter_raw_files(raw_root: Path) -> List[Path]:
    if not raw_root.exists():
        return []
    return sorted(raw_root.glob("ingestion_date=*/raw_events.jsonl"))


def _date_in_range(date_str: str, start: Optional[date], end: Optional[date]) -> bool:
    value = datetime.strptime(date_str, "%Y-%m-%d").date()
    if start and value < start:
        return False
    if end and value > end:
        return False
    return True


def _upsert_by_key(existing_rows: List[dict], new_rows: List[dict], key: str) -> Tuple[List[dict], int]:
    merged: Dict[str, dict] = {row[key]: row for row in existing_rows}
    updates = 0
    for row in new_rows:
        if row[key] in merged:
            updates += 1
        merged[row[key]] = row
    return list(merged.values()), updates


def _silver_row(row: dict) -> dict:
    event_ts = row["event_ts"]
    event_dt = datetime.fromisoformat(event_ts.replace("Z", "+00:00"))
    return {
        "event_id": row["event_id"],
        "event_ts": event_ts,
        "event_date": event_dt.date().isoformat(),
        "event_hour_utc": event_dt.strftime("%Y-%m-%dT%H:00:00Z"),
        "facility_id": row["facility_id"],
        "line_id": row["line_id"],
        "machine_id": row["machine_id"],
        "event_type": row["event_type"],
        # Keep masked SKU token in curated layer as a governance example.
        "sku_id_masked": f"sku***{row['sku_id'][-2:]}",
        "units": row["units"],
        "status": row["status"],
        "error_code": row.get("error_code"),
        "operator_id_masked": (
            f"op***{str(row.get('operator_id_hashed') or '')[-4:]}"
            if row.get("operator_id_hashed")
            else None
        ),
        "is_defect": 1 if row["event_type"] == "defect_event" else 0,
        "is_downtime_event": 1 if row["event_type"] in {"downtime_start", "downtime_end"} else 0,
    }


def _gold_rows(silver_rows: List[dict]) -> List[dict]:
    """Rebuild gold deterministically from silver to avoid partial-aggregation drift."""
    aggregates: Dict[str, dict] = defaultdict(
        lambda: {
            "event_date": "",
            "facility_id": "",
            "line_id": "",
            "throughput_units": 0,
            "defect_events": 0,
            "downtime_events": 0,
            "total_events": 0,
            "defect_rate": 0.0,
        }
    )
    for row in silver_rows:
        key = f"{row['event_date']}|{row['facility_id']}|{row['line_id']}"
        target = aggregates[key]
        target["event_date"] = row["event_date"]
        target["facility_id"] = row["facility_id"]
        target["line_id"] = row["line_id"]
        target["throughput_units"] += int(row["units"])
        target["defect_events"] += int(row["is_defect"])
        target["downtime_events"] += int(row["is_downtime_event"])
        target["total_events"] += 1
    rows = []
    for key in sorted(aggregates):
        row = aggregates[key]
        if row["total_events"] > 0:
            row["defect_rate"] = round(row["defect_events"] / row["total_events"], 4)
        rows.append(row)
    return rows


def run_incremental_etl(
    data_root: Path,
    schema_path: Path,
    metrics_path: Path,
    history_path: Path,
    quality_metrics_path: Optional[Path] = None,
    security_metrics_path: Optional[Path] = None,
    backfill_start: Optional[date] = None,
    backfill_end: Optional[date] = None,
    fail_on_quality: bool = True,
    optimization_mode: str = "optimized",
) -> Dict:
    run_started = time.perf_counter()
    run_started_at = datetime.now(timezone.utc).isoformat()

    raw_root = data_root / "raw"
    bronze_path = data_root / "bronze" / "events.jsonl"
    silver_path = data_root / "silver" / "events_clean.jsonl"
    gold_path = data_root / "gold" / "daily_line_kpis.jsonl"
    state_root = data_root / "state"
    bronze_manifest_path = state_root / "bronze_manifest.json"

    bronze_manifest = read_json(bronze_manifest_path)
    processed_files: Dict[str, str] = bronze_manifest.get("processed_files", {})

    bronze_existing = read_jsonl(bronze_path)
    silver_existing = read_jsonl(silver_path)
    gold_existing = read_jsonl(gold_path)

    raw_files = _iter_raw_files(raw_root)
    new_bronze_rows: List[dict] = []
    raw_files_considered = 0
    raw_files_skipped = 0
    invalid_records = 0

    for raw_file in raw_files:
        ingestion_date = raw_file.parent.name.split("=", 1)[1]
        if not _date_in_range(ingestion_date, backfill_start, backfill_end):
            continue
        raw_files_considered += 1
        file_hash = _sha256(raw_file)
        manifest_key = str(raw_file.relative_to(data_root))
        if optimization_mode == "optimized" and processed_files.get(manifest_key) == file_hash:
            raw_files_skipped += 1
            continue

        rows = read_jsonl(raw_file)
        for row in rows:
            # Protect retry behavior by enforcing event_id presence.
            if "event_id" not in row:
                invalid_records += 1
                continue
            row["ingestion_date"] = ingestion_date
            new_bronze_rows.append(row)
        processed_files[manifest_key] = file_hash

    # Build every layer in memory first. Nothing is written until the quality gate decides,
    # so a failed run leaves bronze, silver, gold, and the file manifest as they were, and a
    # rejected file is read and checked again on the next run.
    bronze_merged, bronze_updates = _upsert_by_key(bronze_existing, new_bronze_rows, "event_id")

    silver_updates = 0
    gold_rows: List[dict] = gold_existing
    silver_merged = silver_existing
    should_rebuild_curated = bool(new_bronze_rows) or optimization_mode == "baseline"
    if should_rebuild_curated:
        # Rows missing a field silver needs cannot be curated; schema validation on bronze
        # reports them, so the gate fails cleanly instead of the build raising KeyError.
        silver_new_rows = [_silver_row(row) for row in bronze_merged if SILVER_SOURCE_FIELDS <= row.keys()]
        silver_merged, silver_updates = _upsert_by_key(silver_existing, silver_new_rows, "event_id")
        gold_rows = _gold_rows(silver_merged)

    gate_started = time.perf_counter()
    quality_results = run_quality_checks(
        incoming_rows=new_bronze_rows,
        bronze_rows=bronze_merged,
        silver_rows=silver_merged,
        raw_schema_validator=build_validator(schema_path),
    )
    gate_seconds = time.perf_counter() - gate_started
    quality_failed = quality_results["status"] == "failed"
    publish = not (fail_on_quality and quality_failed)
    if publish:
        write_jsonl(bronze_path, sorted(bronze_merged, key=lambda row: row["event_id"]))
        write_json(bronze_manifest_path, {"processed_files": processed_files})
        if should_rebuild_curated:
            write_jsonl(silver_path, sorted(silver_merged, key=lambda row: row["event_id"]))
            write_jsonl(gold_path, gold_rows)

    total_seconds = time.perf_counter() - run_started
    # latency_seconds keeps its earlier meaning (read, transform, write) so benchmarks stay
    # comparable; the gate's own cost is reported separately.
    elapsed_seconds = total_seconds - gate_seconds
    bronze_new = len(new_bronze_rows)
    throughput_rows_per_second = round(bronze_new / elapsed_seconds, 2) if elapsed_seconds > 0 else 0.0
    security_metrics = {
        "silver_rows_with_masked_operator_id": sum(
            1 for row in silver_merged if row.get("operator_id_masked")
        ),
        "silver_rows_with_masked_sku_id": sum(
            1 for row in silver_merged if row.get("sku_id_masked")
        ),
        "silver_total_rows": len(silver_merged),
    }
    security_metrics["operator_masking_coverage_pct"] = (
        round(
            100.0
            * security_metrics["silver_rows_with_masked_operator_id"]
            / security_metrics["silver_total_rows"],
            2,
        )
        if security_metrics["silver_total_rows"] > 0
        else 0.0
    )
    security_metrics["sku_masking_coverage_pct"] = (
        round(
            100.0
            * security_metrics["silver_rows_with_masked_sku_id"]
            / security_metrics["silver_total_rows"],
            2,
        )
        if security_metrics["silver_total_rows"] > 0
        else 0.0
    )

    metrics = {
        "run_started_at_utc": run_started_at,
        "run_type": "backfill" if backfill_start or backfill_end else "incremental",
        "raw_files_considered": raw_files_considered,
        "raw_files_skipped_no_change": raw_files_skipped,
        "bronze_new_rows": bronze_new,
        "bronze_total_rows": len(bronze_merged),
        "bronze_updates_on_existing_keys": bronze_updates,
        "silver_total_rows": len(silver_merged),
        "silver_updates_on_existing_keys": silver_updates,
        "gold_total_rows": len(gold_rows),
        "invalid_records_skipped": invalid_records,
        "latency_seconds": round(elapsed_seconds, 4),
        "quality_gate_seconds": round(gate_seconds, 4),
        "total_seconds": round(total_seconds, 4),
        "throughput_rows_per_second": throughput_rows_per_second,
        "data_quality": {
            "expected_rows_from_new_files": bronze_new + invalid_records,
            "accepted_rows_from_new_files": bronze_new,
            "rejected_rows_from_new_files": invalid_records,
        },
        "quality_checks": quality_results,
        "security_metrics": security_metrics,
        "optimization_mode": optimization_mode,
        "published": publish,
    }

    if fail_on_quality:
        metrics["run_status"] = "failed" if quality_results["status"] == "failed" else "passed"
    else:
        metrics["run_status"] = "passed_with_warnings" if quality_results["status"] == "failed" else "passed"

    write_json(metrics_path, metrics)
    if quality_metrics_path is not None:
        write_json(
            quality_metrics_path,
            {
                "run_started_at_utc": run_started_at,
                "run_status": metrics["run_status"],
                **quality_results,
            },
        )
    if security_metrics_path is not None:
        write_json(
            security_metrics_path,
            {
                "run_started_at_utc": run_started_at,
                "run_status": metrics["run_status"],
                **security_metrics,
            },
        )
    history_path.parent.mkdir(parents=True, exist_ok=True)
    with history_path.open("a", encoding="utf-8") as hist:
        hist.write(json.dumps(metrics, sort_keys=True) + "\n")
    if fail_on_quality and quality_results["status"] == "failed":
        failed_list = ",".join(quality_results["failed_checks"])
        raise RuntimeError(f"Quality checks failed: {failed_list}")
    return metrics
