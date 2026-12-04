#!/usr/bin/env bash
set -euo pipefail

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Virtualenv missing. Run: make bootstrap"
  exit 1
fi

.venv/bin/python -m src.wasp_pipeline.run_etl \
  --data-root data \
  --metrics-path metrics/baseline-latest.json \
  --history-path metrics/run-history.jsonl \
  --optimization-mode optimized
