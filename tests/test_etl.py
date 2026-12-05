import json
from datetime import date
from pathlib import Path

import pytest

from src.wasp_ingestion.ingest_raw import ingest
from src.wasp_pipeline.analytics import build_kpis
from src.wasp_pipeline.etl import run_incremental_etl
from src.wasp_pipeline.storage import read_jsonl

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "contracts" / "raw_events.schema.json"


def _event(event_id, units=10, event_type="throughput_tick", ts="2026-12-04T22:00:00Z", **extra):
    row = {
        "event_id": event_id,
        "event_ts": ts,
        "facility_id": "FC-AB12",
        "line_id": "L1",
        "machine_id": "M-01",
        "event_type": event_type,
        "sku_id": "SKU-100",
        "units": units,
        "status": "ok",
        "error_code": None,
        "operator_id_hashed": "h_8abf31",
    }
    row.update(extra)
    return row


def _write_raw(data_root: Path, ingestion_date: str, rows) -> Path:
    path = data_root / "raw" / f"ingestion_date={ingestion_date}" / "raw_events.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return path


def _run(data_root: Path, **kwargs):
    return run_incremental_etl(
        data_root=data_root,
        schema_path=SCHEMA,
        metrics_path=data_root / "metrics" / "latest.json",
        history_path=data_root / "metrics" / "history.jsonl",
        **kwargs,
    )


def _layers(data_root: Path):
    return {
        name: (data_root / rel).read_text(encoding="utf-8") if (data_root / rel).exists() else None
        for name, rel in {
            "bronze": "bronze/events.jsonl",
            "silver": "silver/events_clean.jsonl",
            "gold": "gold/daily_line_kpis.jsonl",
            "manifest": "state/bronze_manifest.json",
        }.items()
    }


def test_first_run_builds_all_layers_with_masking(tmp_path):
    _write_raw(tmp_path, "2026-12-04", [_event("evt-000001"), _event("evt-000002", 1, "defect_event")])
    metrics = _run(tmp_path)
    assert metrics["run_status"] == "passed"
    assert metrics["bronze_new_rows"] == 2
    silver = read_jsonl(tmp_path / "silver" / "events_clean.jsonl")
    assert {row["operator_id_masked"] for row in silver} == {"op***bf31"}
    assert all("operator_id_hashed" not in row and "sku_id" not in row for row in silver)
    gold = read_jsonl(tmp_path / "gold" / "daily_line_kpis.jsonl")
    assert gold == [
        {
            "event_date": "2026-12-04",
            "facility_id": "FC-AB12",
            "line_id": "L1",
            "throughput_units": 11,
            "defect_events": 1,
            "downtime_events": 0,
            "total_events": 2,
            "defect_rate": 0.5,
        }
    ]


def test_unchanged_rerun_skips_files_and_leaves_layers_identical(tmp_path):
    _write_raw(tmp_path, "2026-12-04", [_event("evt-000001")])
    _run(tmp_path)
    before = _layers(tmp_path)
    metrics = _run(tmp_path)
    assert metrics["raw_files_skipped_no_change"] == 1
    assert metrics["bronze_new_rows"] == 0
    assert _layers(tmp_path) == before


def test_changed_file_upserts_on_event_id(tmp_path):
    raw = _write_raw(tmp_path, "2026-12-04", [_event("evt-000001", 10), _event("evt-000002", 5)])
    _run(tmp_path)
    raw.write_text(json.dumps(_event("evt-000001", 99)) + "\n", encoding="utf-8")
    metrics = _run(tmp_path)
    assert metrics["bronze_updates_on_existing_keys"] == 1
    silver = {row["event_id"]: row for row in read_jsonl(tmp_path / "silver" / "events_clean.jsonl")}
    assert silver["evt-000001"]["units"] == 99
    assert len(silver) == 2


def test_backfill_only_processes_the_window(tmp_path):
    _write_raw(tmp_path, "2026-12-01", [_event("evt-000001", ts="2026-12-01T10:00:00Z")])
    _write_raw(tmp_path, "2026-12-03", [_event("evt-000003", ts="2026-12-03T10:00:00Z")])
    metrics = _run(tmp_path, backfill_start=date(2026, 12, 3), backfill_end=date(2026, 12, 3))
    assert metrics["run_type"] == "backfill"
    assert metrics["raw_files_considered"] == 1
    assert [row["event_id"] for row in read_jsonl(tmp_path / "bronze" / "events.jsonl")] == ["evt-000003"]


def test_failed_quality_gate_publishes_nothing(tmp_path):
    _write_raw(tmp_path, "2026-12-03", [_event("evt-000001")])
    _run(tmp_path)
    before = _layers(tmp_path)

    # A file dropped straight into raw/ can bypass ingestion's schema check.
    _write_raw(tmp_path, "2026-12-04", [_event("evt-000009", units=-5)])
    with pytest.raises(RuntimeError, match="schema_validation"):
        _run(tmp_path)

    assert _layers(tmp_path) == before
    history = read_jsonl(tmp_path / "metrics" / "history.jsonl")
    assert history[-1]["run_status"] == "failed"
    assert history[-1]["published"] is False


def test_row_missing_a_required_field_fails_the_gate_not_the_build(tmp_path):
    row = _event("evt-000010")
    del row["event_ts"]
    _write_raw(tmp_path, "2026-12-04", [row])
    with pytest.raises(RuntimeError, match="schema_validation"):
        _run(tmp_path)
    assert _layers(tmp_path)["silver"] is None


def test_failed_file_is_checked_again_after_it_is_fixed(tmp_path):
    raw = _write_raw(tmp_path, "2026-12-04", [_event("evt-000009", units=-5)])
    with pytest.raises(RuntimeError):
        _run(tmp_path)
    raw.write_text(json.dumps(_event("evt-000009", units=5)) + "\n", encoding="utf-8")
    metrics = _run(tmp_path)
    assert metrics["run_status"] == "passed"
    assert metrics["bronze_new_rows"] == 1


def test_warnings_mode_publishes_and_marks_the_run(tmp_path):
    _write_raw(tmp_path, "2026-12-04", [_event("evt-000009", units=-5)])
    metrics = _run(tmp_path, fail_on_quality=False)
    assert metrics["run_status"] == "passed_with_warnings"
    assert metrics["published"] is True
    assert read_jsonl(tmp_path / "silver" / "events_clean.jsonl")


def test_ingest_rejects_rows_that_break_the_contract(tmp_path, capsys):
    source = tmp_path / "in.jsonl"
    rows = [_event("evt-000001"), _event("evt-000002", event_type="not_real"), _event("short")]
    source.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    valid, invalid = ingest(source, SCHEMA, tmp_path / "raw")
    assert (valid, invalid) == (1, 2)
    assert "[INVALID]" in capsys.readouterr().out


def test_kpis_from_silver(tmp_path):
    _write_raw(
        tmp_path,
        "2026-12-04",
        [_event("evt-000001", 40), _event("evt-000002", 2, "defect_event"), _event("evt-000003", 0, "downtime_start")],
    )
    _run(tmp_path)
    kpis = build_kpis(tmp_path, tmp_path / "kpis.json")["kpis"]
    assert kpis == {"total_throughput_units": 42, "defect_rate": 0.3333, "downtime_event_rate": 0.3333}
