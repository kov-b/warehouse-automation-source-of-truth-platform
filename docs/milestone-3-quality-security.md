# WASP Milestone 3 Quality + Security Controls

## Automated quality checks

The ETL run executes quality gates and records pass/fail state:

1. **Completeness:** required silver fields must be populated.
2. **Uniqueness:** `event_id` duplicates are checked across bronze and silver.
3. **Schema validation summary:** bronze rows are validated against `raw_events.schema.json`.

Fail behavior:
- Default run behavior is fail-fast (`run_status=failed`) when any check fails.
- For exploratory runs, `--allow-quality-warnings` records failures without exiting non-zero.

## Monitoring-friendly outputs

- Full run metrics: `metrics/baseline-latest.json`
- Run history: `metrics/run-history.jsonl`
- Quality-only summary: `metrics/quality-latest.json`
- Security-only summary: `metrics/security-latest.json`

## Curated-layer masking examples

In silver outputs:
- `operator_id_masked` (e.g., `op***ab12`)
- `sku_id_masked` (e.g., `sku***00`)

These fields demonstrate governance-safe publishing patterns for downstream consumers.
