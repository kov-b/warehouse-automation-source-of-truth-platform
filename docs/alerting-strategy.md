# WASP Alerting Strategy (Milestone 6)

## Alert classes

1. **Critical (page)**
   - `run_status != passed`
   - quality checks failed
   - pipeline did not produce expected output artifacts

2. **High (ticket + chat)**
   - no-change rerun latency SLO breach
   - repeated retries/backfills for same partition

3. **Medium (daily digest)**
   - throughput regression trend
   - cost-per-million increase trend

## Alert inputs

- `metrics/baseline-latest.json`
- `metrics/quality-latest.json`
- `metrics/security-latest.json`
- `metrics/benchmark-m4.json` (performance/cost trend checks)

## Recommended routing

- Critical: on-call data engineer
- High: data platform squad channel
- Medium: weekly platform review report
