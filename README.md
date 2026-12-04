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
```

This will validate sample events against `contracts/raw_events.schema.json` and write valid rows into:

`data/raw/ingestion_date=YYYY-MM-DD/raw_events.jsonl`

## Core design principles

- **Source-of-truth first:** raw contracts are explicit and versioned.
- **Operationally safe:** ingestion is idempotent for repeatable local runs.
- **Quality by default:** contract validation blocks malformed records.
- **Extensible:** Milestone 2 can add orchestration and incremental loads without structural rewrites.

## Planned next milestones

- Milestone 2: Incremental ETL/ELT and orchestrated runs
- Milestone 3: Data quality dashboards and PII controls
- Milestone 4: Performance and cost benchmarks
- Milestone 5: Curated marts and trusted business metrics
- Milestone 6: Monitoring, SLOs, and incident runbooks
