# WASP PII and Data Governance Policy (Milestone 3)

## Scope

This policy governs raw, bronze, silver, and gold data assets in WASP.

## Data classification

- **Restricted:** direct PII (none expected in current sample feed)
- **Sensitive pseudonymous:** hashed operator identifiers (`operator_id_hashed`) in raw/bronze
- **Internal analytics:** operational metrics and event telemetry in silver/gold

## Handling rules

1. Direct PII is not allowed in this repository's sample datasets.
2. Pseudonymous identifiers from upstream are masked in curated outputs:
   - `operator_id_masked`
   - `sku_id_masked`
3. Curated layers must not expose raw pseudonymous keys unnecessarily.
4. Schema contracts and quality checks gate malformed or drifting data.
5. Run metrics and quality/security summaries are persisted for audit visibility.

## Enforcement artifacts

- Contract: `contracts/raw_events.schema.json`
- Quality checks: `src/wasp_pipeline/quality.py`
- Metrics outputs:
  - `metrics/quality-latest.json`
  - `metrics/security-latest.json`
  - `metrics/run-history.jsonl`
