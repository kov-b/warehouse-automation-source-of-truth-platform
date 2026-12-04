import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Tuple

from src.wasp_ingestion.contracts import build_validator


def ingest(input_path: Path, schema_path: Path, output_root: Path) -> Tuple[int, int]:
    validator = build_validator(schema_path)
    ingestion_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    target_dir = output_root / f"ingestion_date={ingestion_date}"
    target_dir.mkdir(parents=True, exist_ok=True)
    output_path = target_dir / "raw_events.jsonl"

    valid = 0
    invalid = 0

    with input_path.open("r", encoding="utf-8") as infile, output_path.open(
        "w", encoding="utf-8"
    ) as outfile:
        for line_number, line in enumerate(infile, start=1):
            raw_line = line.strip()
            if not raw_line:
                continue
            payload = json.loads(raw_line)
            errors = sorted(validator.iter_errors(payload), key=lambda err: err.path)
            if errors:
                invalid += 1
                print(
                    f"[INVALID] line={line_number} reason={errors[0].message}",
                    flush=True,
                )
                continue
            outfile.write(json.dumps(payload) + "\n")
            valid += 1

    return valid, invalid


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and ingest raw events.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--schema", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    args = parser.parse_args()

    valid, invalid = ingest(args.input, args.schema, args.output_root)
    print(f"[SUMMARY] valid={valid} invalid={invalid}", flush=True)


if __name__ == "__main__":
    main()
