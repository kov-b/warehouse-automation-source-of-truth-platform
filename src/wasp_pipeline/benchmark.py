import argparse
import json
import random
import shutil
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict

from src.wasp_pipeline.etl import run_incremental_etl


def _generate_synthetic_raw(raw_root: Path, total_rows: int, partitions: int) -> None:
    raw_root.mkdir(parents=True, exist_ok=True)
    base_day = datetime(2026, 12, 1, tzinfo=timezone.utc)
    rows_per_partition = total_rows // partitions
    event_counter = 0
    for partition in range(partitions):
        day = (base_day + timedelta(days=partition)).strftime("%Y-%m-%d")
        partition_dir = raw_root / f"ingestion_date={day}"
        partition_dir.mkdir(parents=True, exist_ok=True)
        out = partition_dir / "raw_events.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for idx in range(rows_per_partition):
                event_counter += 1
                event_ts = (base_day + timedelta(days=partition, seconds=idx % 3600)).isoformat().replace("+00:00", "Z")
                row = {
                    "event_id": f"evt-{event_counter:08d}",
                    "event_ts": event_ts,
                    "facility_id": "FC-AB12",
                    "line_id": f"L{(idx % 5) + 1}",
                    "machine_id": f"M-{(idx % 12) + 1:02d}",
                    "event_type": random.choice(["throughput_tick", "defect_event", "downtime_start", "downtime_end"]),
                    "sku_id": f"SKU-{100 + (idx % 30)}",
                    "units": random.randint(0, 50),
                    "status": random.choice(["ok", "warning", "error"]),
                    "error_code": None,
                    "operator_id_hashed": f"h_{(idx % 4000):04d}",
                }
                f.write(json.dumps(row) + "\n")


def _run_mode(project_root: Path, mode: str, data_root: Path, schema_path: Path) -> Dict:
    metrics_dir = project_root / "metrics" / "bench-temp" / mode
    metrics_dir.mkdir(parents=True, exist_ok=True)
    history = metrics_dir / "run-history.jsonl"

    first = run_incremental_etl(
        data_root=data_root,
        schema_path=schema_path,
        metrics_path=metrics_dir / "latest.json",
        history_path=history,
        quality_metrics_path=metrics_dir / "quality.json",
        security_metrics_path=metrics_dir / "security.json",
        optimization_mode=mode,
    )
    second = run_incremental_etl(
        data_root=data_root,
        schema_path=schema_path,
        metrics_path=metrics_dir / "latest-2.json",
        history_path=history,
        quality_metrics_path=metrics_dir / "quality-2.json",
        security_metrics_path=metrics_dir / "security-2.json",
        optimization_mode=mode,
    )
    return {"first_run": first, "second_run_no_change": second}


def _estimate_cost_per_million_rows(latency_seconds: float, rows_processed: int) -> float:
    if rows_processed <= 0:
        return 0.0
    # Simple, explicit model for benchmark comparison:
    # cost = runtime_hours * (single-worker vCPU hourly + memory hourly)
    runtime_hours = latency_seconds / 3600.0
    vcpu_hour_usd = 0.18
    memory_hour_usd = 0.04
    run_cost = runtime_hours * (vcpu_hour_usd + memory_hour_usd)
    return round((run_cost / rows_processed) * 1_000_000, 6)


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark baseline vs optimized ETL execution modes.")
    parser.add_argument("--project-root", type=Path, default=Path("."))
    parser.add_argument("--rows", type=int, default=20000)
    parser.add_argument("--partitions", type=int, default=4)
    parser.add_argument("--output", type=Path, default=Path("metrics/benchmark-m4.json"))
    args = parser.parse_args()

    project_root = args.project_root.resolve()
    benchmark_source_raw_root = project_root / "data" / "benchmark-source-raw"
    if benchmark_source_raw_root.exists():
        shutil.rmtree(benchmark_source_raw_root)
    benchmark_source_raw_root.mkdir(parents=True, exist_ok=True)
    _generate_synthetic_raw(benchmark_source_raw_root, args.rows, args.partitions)
    schema_path = project_root / "contracts" / "raw_events.schema.json"

    benchmark_data_root = project_root / "data" / "benchmark"
    if benchmark_data_root.exists():
        shutil.rmtree(benchmark_data_root)
    baseline_root = benchmark_data_root / "baseline"
    optimized_root = benchmark_data_root / "optimized"
    (baseline_root / "raw").mkdir(parents=True, exist_ok=True)
    (optimized_root / "raw").mkdir(parents=True, exist_ok=True)
    for src_file in benchmark_source_raw_root.rglob("raw_events.jsonl"):
        rel = src_file.relative_to(benchmark_source_raw_root)
        baseline_target = baseline_root / "raw" / rel
        optimized_target = optimized_root / "raw" / rel
        baseline_target.parent.mkdir(parents=True, exist_ok=True)
        optimized_target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, baseline_target)
        shutil.copy2(src_file, optimized_target)

    baseline = _run_mode(project_root, "baseline", baseline_root, schema_path)
    optimized = _run_mode(project_root, "optimized", optimized_root, schema_path)

    baseline_second = baseline["second_run_no_change"]
    optimized_second = optimized["second_run_no_change"]
    speedup = (
        round(
            baseline_second["latency_seconds"] / optimized_second["latency_seconds"],
            2,
        )
        if optimized_second["latency_seconds"] > 0
        else 0.0
    )

    result = {
        "benchmark_generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "rows": args.rows,
            "partitions": args.partitions,
        },
        "baseline_mode": baseline,
        "optimized_mode": optimized,
        "second_run_no_change_speedup_x": speedup,
        "cost_estimate_per_million_rows_usd": {
            "baseline_first_run": _estimate_cost_per_million_rows(
                baseline["first_run"]["latency_seconds"],
                max(1, baseline["first_run"]["bronze_total_rows"]),
            ),
            "optimized_first_run": _estimate_cost_per_million_rows(
                optimized["first_run"]["latency_seconds"],
                max(1, optimized["first_run"]["bronze_total_rows"]),
            ),
            "baseline_second_run_no_change": _estimate_cost_per_million_rows(
                baseline_second["latency_seconds"],
                max(1, baseline_second["bronze_total_rows"]),
            ),
            "optimized_second_run_no_change": _estimate_cost_per_million_rows(
                optimized_second["latency_seconds"],
                max(1, optimized_second["bronze_total_rows"]),
            ),
        },
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
