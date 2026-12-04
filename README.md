# Warehouse Automation Source-of-Truth Platform (WASP)

WASP is a production-style data engineering starter platform for warehouse automation and packaging analytics.
This repository is aligned to Milestone 1 of the project plan:

- Foundation repository structure
- Local developer bootstrap
- Raw ingestion path
- Schema contracts v1
- Architecture documentation

## Milestone 1 scope (completed here)

1. Repository scaffolding and conventions
2. Local Python bootstrap and commands
3. Raw-zone ingestion script with JSON Schema contract checks
4. Initial data contracts and sample source data
5. Architecture diagram and design notes

## Repository layout

```text
contracts/                 JSON Schema contracts (v1)
data/
  sample/                  Sample source events
  raw/                     Ingestion output partitioned by date
docs/                      Architecture and data contracts docs
scripts/                   Local bootstrap helpers
src/wasp_ingestion/        Ingestion and validation code
```

## Quick start

```bash
make bootstrap
make ingest-sample
make run-etl
make build-kpis
make benchmark
```

This will validate sample events against `contracts/raw_events.schema.json` and write valid rows into:

`data/raw/ingestion_date=YYYY-MM-DD/raw_events.jsonl`

Then incremental ETL will produce:

- `data/bronze/events.jsonl`
- `data/silver/events_clean.jsonl`
- `data/gold/daily_line_kpis.jsonl`
- `metrics/baseline-latest.json`
- `metrics/run-history.jsonl`
- `metrics/quality-latest.json`
- `metrics/security-latest.json`
- `metrics/benchmark-m4.json`
- `metrics/kpi-summary.json`

## Milestone 2 behavior (incremental, idempotent, retry-safe)

- **Incremental bronze ingestion:** raw input files are tracked in `data/state/bronze_manifest.json` using file hashes.
- **Idempotent merge semantics:** bronze and silver rows are keyed by `event_id`; reruns update or preserve rows without duplication.
- **Retry-safe runs:** if a task fails and reruns, already-processed raw files are skipped unless content changed.
- **Deterministic gold rebuild:** gold aggregates are rebuilt from silver each run to avoid partial aggregate drift.

## Milestone 3 quality and security controls

- **Automated quality checks:** completeness, event_id uniqueness, and schema validation summary.
- **Fail/report behavior:** ETL fails fast on quality errors by default; optional warning mode via:

```bash
.venv/bin/python -m src.wasp_pipeline.run_etl --allow-quality-warnings
```

- **Governance artifacts:**
  - `docs/pii-policy.md`
  - `docs/access-role-matrix.md`
  - `docs/milestone-3-quality-security.md`

## Milestone 4 performance and cost optimization

- **Optimization strategy modes:** baseline vs optimized ETL execution.
- **Partition/distribution simulation:** benchmark dataset generated across multiple ingestion-date partitions.
- **Benchmark script:** `scripts/run_benchmark.sh [rows] [partitions]`
- **Benchmark documentation:** `docs/milestone-4-performance-cost.md`

## Milestone 5 consumer analytics

- Canonical KPI logic: `sql/trusted-kpi-queries.sql`
- KPI summary artifact: `metrics/kpi-summary.json`
- Consumer docs: `docs/milestone-5-consumer-analytics.md`

## Milestone 6 production readiness

- SLA/SLO targets: `docs/slo-sla.md`
- Alerting strategy: `docs/alerting-strategy.md`
- Incident runbook: `docs/incident-runbook.md`
- Postmortem template: `docs/postmortem-template.md`

## Orchestrator-friendly entrypoints

```bash
scripts/run_incremental_etl.sh
scripts/backfill.sh 2026-12-01 2026-12-04
scripts/run_benchmark.sh 20000 4
scripts/build_kpis.sh
```

Equivalent Make targets:

```bash
make run-etl
make backfill START_DATE=2026-12-01 END_DATE=2026-12-04
make benchmark
make build-kpis
```

## Demo: measurable outputs already available

After running `make ingest-sample && make run-etl && make build-kpis`, you can immediately inspect:

- **KPI summary** in `metrics/kpi-summary.json` (throughput, defect rate, downtime event rate)
- **Quality/security health** in `metrics/quality-latest.json` and `metrics/security-latest.json`
- **Performance/cost benchmark** in `metrics/benchmark-m4.json` (baseline vs optimized comparisons)

## Core design principles

- **Source-of-truth first:** raw contracts are explicit and versioned.
- **Operationally safe:** ingestion is idempotent for repeatable local runs.
- **Quality by default:** contract validation blocks malformed records.
- **Extensible:** Milestone 2 can add orchestration and incremental loads without structural rewrites.

## Planned next milestones

- Ongoing: expand KPI catalog and production integrations
