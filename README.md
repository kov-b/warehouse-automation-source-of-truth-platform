# Warehouse Automation Source-of-Truth Platform (WASP)

WASP is a production-style data engineering platform for warehouse automation and packaging analytics. It demonstrates end-to-end ownership of ingestion, incremental ETL/ELT, data quality and governance controls, performance benchmarking, consumer-ready KPIs, and operational readiness artifacts.

Everything runs locally on synthetic sample data with only `jsonschema` as a dependency.

## Why this project exists

Warehouse and packaging systems generate heterogeneous event streams (telemetry, throughput, defects, downtime). Teams need a governed source-of-truth layer that is:

- contract-first and validation-gated
- incremental, idempotent, and retry-safe
- measurable for latency, throughput, quality, and cost
- consumer-ready for BI/DS KPI usage
- operable with SLOs, alerts, and incident runbooks

## Architecture

```text
+------------------+      +------------------+      +------------------------+
| Source Events    | ---> | Contract Gate    | ---> | Raw Zone (partitioned) |
| sample JSONL     |      | JSON Schema v1   |      | ingestion_date=*       |
+------------------+      +------------------+      +------------------------+
                                                             |
                                                             v
+------------------+      +------------------+      +------------------------+
| Gold KPIs        | <--- | Silver Clean     | <--- | Bronze Events          |
| daily line mart  |      | masked curated   |      | event_id upserts       |
+------------------+      +------------------+      +------------------------+
         |
         v
+------------------+      +------------------+      +------------------------+
| KPI Summary      |      | Quality/Security |      | Benchmark + Cost       |
| metrics/kpi-*.json|     | metrics/*-latest |      | metrics/benchmark-m4   |
+------------------+      +------------------+      +------------------------+
```

## Features

- **Contract-first ingestion** with JSON Schema validation (`contracts/raw_events.schema.json`)
- **Incremental bronze/silver/gold ETL** with file-hash manifest tracking and `event_id` upserts
- **Retry-safe/idempotent execution** and date-window backfill commands
- **Write-audit-publish quality gate** (completeness, uniqueness, schema validation): every layer is built in memory and written only if the gate passes, so a failed run publishes nothing and the rejected file is checked again next run
- **Governance controls** including PII policy docs, access role matrix, and curated masking fields
- **Performance/cost benchmarking** with baseline vs optimized modes
- **Consumer analytics layer** with trusted SQL KPI logic and machine-readable KPI summary
- **Production-readiness docs** for SLA/SLO, alerting, incident response, and postmortems

## Repository layout

```text
contracts/                 JSON Schema contracts (v1)
data/sample/               Sample source events
docs/                      Architecture, quality, ops, and release docs
metrics/                   Committed run/benchmark/KPI artifacts
scripts/                   Bootstrap, ETL, backfill, benchmark, KPI helpers
sql/                       Trusted consumer KPI SQL
src/wasp_ingestion/        Raw ingestion + schema validation
src/wasp_pipeline/         Incremental ETL, quality, analytics, benchmark
.github/                   PR/issue templates and CI workflow
```

## Tests

```bash
pip install -r requirements.txt pytest
pytest -q
```

The tests cover layer builds and masking, no-change reruns, upserts on `event_id`, backfill windows, the quality gate blocking publish, contract rejection at ingestion, and KPI math.

## Quickstart

```bash
make bootstrap
make ingest-sample
make run-etl
make build-kpis
```

Optional performance benchmark:

```bash
make benchmark
# or
scripts/run_benchmark.sh 20000 4
```

### Expected outputs

After quickstart:

- `data/raw/ingestion_date=YYYY-MM-DD/raw_events.jsonl`
- `data/bronze/events.jsonl`
- `data/silver/events_clean.jsonl`
- `data/gold/daily_line_kpis.jsonl`
- `metrics/baseline-latest.json`
- `metrics/quality-latest.json`
- `metrics/security-latest.json`
- `metrics/kpi-summary.json`

### Example KPI summary

Committed sample output from `metrics/kpi-summary.json`:

```json
{
  "kpis": {
    "total_throughput_units": 43,
    "defect_rate": 0.3333,
    "downtime_event_rate": 0.3333
  }
}
```

## Metrics highlights (evidence-backed)

Values below are from committed repository artifacts and represent local/demo runs, not production SLAs.

| Area | Metric | Measured value | Source |
|---|---|---:|---|
| First-load baseline | Latency | 0.0022 sec | `metrics/baseline-first-load.json` |
| First-load baseline | Throughput | 1384.32 rows/sec | `metrics/baseline-first-load.json` |
| Quality | Accepted / rejected | 3 / 0 | `metrics/baseline-first-load.json` |
| Security | Masking coverage | 100% operator + 100% sku | `metrics/baseline-first-load.json` |
| Benchmark (20k rows / 4 partitions) | No-change rerun speedup | 2.38x (optimized vs baseline; ETL latency, gate timed separately) | `metrics/benchmark-m4.json` |
| Cost estimate | No-change cost / 1M rows | $0.000906 → $0.000381 | `metrics/benchmark-m4.json` |
| Consumer KPIs | Throughput / defect / downtime | 43 / 0.3333 / 0.3333 | `metrics/kpi-summary.json` |

## Roadmap

- Add CI/release badges after release workflow stabilizes
- Broaden KPI catalog and warehouse-dialect SQL packs
- Integrate orchestrator DAG packaging (Airflow/Prefect/Dagster)
- Harden cloud deployment patterns (object storage + warehouse backends)

## License

MIT. See `LICENSE`.

## Contributing

See `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `SECURITY.md`.
