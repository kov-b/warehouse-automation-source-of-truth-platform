#!/usr/bin/env bash
set -euo pipefail

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Virtualenv missing. Run: make bootstrap"
  exit 1
fi

.venv/bin/python -m src.wasp_pipeline.analytics \
  --data-root data \
  --output metrics/kpi-summary.json
