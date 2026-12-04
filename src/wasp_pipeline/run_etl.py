import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from src.wasp_pipeline.etl import run_incremental_etl


def _parse_date(value: Optional[str]) -> Optional[datetime.date]:
    if value is None:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run WASP incremental ETL pipeline.")
    parser.add_argument("--data-root", default="data", type=Path)
    parser.add_argument("--schema", default="contracts/raw_events.schema.json", type=Path)
    parser.add_argument("--metrics-path", default="metrics/baseline-latest.json", type=Path)
    parser.add_argument("--history-path", default="metrics/run-history.jsonl", type=Path)
    parser.add_argument("--quality-metrics-path", default="metrics/quality-latest.json", type=Path)
    parser.add_argument("--security-metrics-path", default="metrics/security-latest.json", type=Path)
    parser.add_argument("--start-date", default=None, help="Backfill start date (YYYY-MM-DD)")
    parser.add_argument("--end-date", default=None, help="Backfill end date (YYYY-MM-DD)")
    parser.add_argument(
        "--optimization-mode",
        choices=["baseline", "optimized"],
        default="optimized",
        help="Execution strategy for performance benchmarking and tuning.",
    )
    parser.add_argument(
        "--allow-quality-warnings",
        action="store_true",
        help="Do not fail non-zero when quality checks fail.",
    )
    args = parser.parse_args()

    metrics = run_incremental_etl(
        data_root=args.data_root,
        schema_path=args.schema,
        metrics_path=args.metrics_path,
        history_path=args.history_path,
        quality_metrics_path=args.quality_metrics_path,
        security_metrics_path=args.security_metrics_path,
        backfill_start=_parse_date(args.start_date),
        backfill_end=_parse_date(args.end_date),
        fail_on_quality=not args.allow_quality_warnings,
        optimization_mode=args.optimization_mode,
    )
    print(json.dumps(metrics, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
