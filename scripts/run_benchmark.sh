#!/usr/bin/env bash
set -euo pipefail

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Virtualenv missing. Run: make bootstrap"
  exit 1
fi

ROWS="${1:-20000}"
PARTITIONS="${2:-4}"

.venv/bin/python -m src.wasp_pipeline.benchmark \
  --project-root . \
  --rows "$ROWS" \
  --partitions "$PARTITIONS" \
  --output metrics/benchmark-m4.json
