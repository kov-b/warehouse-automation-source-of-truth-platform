# WASP Incident Runbook (Milestone 6)

## Trigger conditions

- ETL run exits non-zero
- quality gate failure
- missing or stale KPI artifacts

## First 15 minutes

1. Confirm latest run state in `metrics/baseline-latest.json`.
2. Check quality and security summaries for failure context:
   - `metrics/quality-latest.json`
   - `metrics/security-latest.json`
3. Classify severity and open incident channel/thread.
4. If consumer impact exists, send initial update within SLA window.

## Mitigation actions

1. Retry ETL (`make run-etl`) after root-cause triage.
2. If source partitions are suspect, run targeted backfill:
   - `make backfill START_DATE=YYYY-MM-DD END_DATE=YYYY-MM-DD`
3. If quality-only regression blocks publish, run warning mode for diagnostic output:
   - `.venv/bin/python -m src.wasp_pipeline.run_etl --allow-quality-warnings`

## Recovery criteria

- `run_status` is `passed`
- quality checks status is `passed`
- KPI outputs refreshed (`metrics/kpi-summary.json`)

## Post-incident

- Create postmortem from `docs/postmortem-template.md`
- Capture root cause, corrective actions, and prevention tasks
