#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: scripts/backfill.sh START_DATE END_DATE"
  echo "Example: scripts/backfill.sh 2026-12-01 2026-12-04"
  exit 1
fi

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Virtualenv missing. Run: make bootstrap"
  exit 1
fi

START_DATE="$1"
END_DATE="$2"

.venv/bin/python -m src.wasp_pipeline.run_etl \
  --data-root data \
  --metrics-path metrics/baseline-latest.json \
  --history-path metrics/run-history.jsonl \
  --optimization-mode optimized \
  --start-date "$START_DATE" \
  --end-date "$END_DATE"
