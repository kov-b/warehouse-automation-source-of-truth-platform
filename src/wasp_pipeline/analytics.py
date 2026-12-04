import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from src.wasp_pipeline.storage import read_jsonl, write_json


def _safe_div(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return round(numerator / denominator, 4)


def build_kpis(data_root: Path, output_path: Path) -> Dict:
    silver_rows: List[dict] = read_jsonl(data_root / "silver" / "events_clean.jsonl")
    if not silver_rows:
        payload = {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "kpis": {
                "total_throughput_units": 0,
                "defect_rate": 0.0,
                "downtime_event_rate": 0.0,
            },
            "dimensions": {"events": 0, "days": 0, "facilities": 0, "lines": 0},
        }
        write_json(output_path, payload)
        return payload

    throughput_units = sum(int(row.get("units", 0)) for row in silver_rows)
    defect_events = sum(int(row.get("is_defect", 0)) for row in silver_rows)
    downtime_events = sum(int(row.get("is_downtime_event", 0)) for row in silver_rows)
    total_events = len(silver_rows)
    event_days = {row["event_date"] for row in silver_rows}
    facilities = {row["facility_id"] for row in silver_rows}
    lines = {f"{row['facility_id']}|{row['line_id']}" for row in silver_rows}

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "kpis": {
            "total_throughput_units": throughput_units,
            "defect_rate": _safe_div(defect_events, total_events),
            "downtime_event_rate": _safe_div(downtime_events, total_events),
        },
        "dimensions": {
            "events": total_events,
            "days": len(event_days),
            "facilities": len(facilities),
            "lines": len(lines),
        },
    }
    write_json(output_path, payload)
    return payload


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Build consumer-ready KPI metrics from silver layer.")
    parser.add_argument("--data-root", default="data", type=Path)
    parser.add_argument("--output", default="metrics/kpi-summary.json", type=Path)
    args = parser.parse_args()

    payload = build_kpis(args.data_root, args.output)
    print(json.dumps(payload, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
