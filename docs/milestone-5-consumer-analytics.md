# WASP Milestone 5 Consumer Analytics Layer

## Canonical KPIs

1. **Total Throughput Units**
2. **Defect Rate**
3. **Downtime Event Rate**

## Trusted query logic artifacts

- SQL logic: `sql/trusted-kpi-queries.sql`
- Materialized KPI summary output: `metrics/kpi-summary.json`
- Gold aggregate source: `data/gold/daily_line_kpis.jsonl`

## Repro commands

1. Build/refresh pipeline:
   - `make ingest-sample`
   - `make run-etl`
2. Build KPI summary:
   - `make build-kpis`
   - or `scripts/build_kpis.sh`

## Consumer contract

- KPI semantics are stable and explicitly documented in SQL.
- KPI summary is machine-readable JSON suitable for BI and dashboard ingestion.
