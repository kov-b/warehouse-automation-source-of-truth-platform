# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Expand unit/integration tests beyond CI smoke checks
- Add release badges and broader KPI catalog

## [0.1.0] - 2026-12-04

### Added
- Contract-first raw ingestion with JSON Schema validation
- Incremental bronze/silver/gold ETL with idempotent upserts and backfill support
- Automated quality checks with fail-fast reporting behavior
- Governance docs and curated-field masking examples
- Performance/cost benchmark mode (`baseline` vs `optimized`) and committed benchmark artifact
- Consumer KPI layer with trusted SQL and KPI summary artifact
- Production-readiness docs (SLA/SLO, alerting, incident runbook, postmortem template)
- Repository professional polish docs, templates, MIT license, and CI smoke workflow

### Measured (local/demo evidence)
- First-load latency/throughput from `metrics/baseline-first-load.json`
- Optimized no-change rerun speedup from `metrics/benchmark-m4.json`
- KPI snapshot from `metrics/kpi-summary.json`

[Unreleased]: https://github.com/kov-b/warehouse-automation-source-of-truth-platform/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/kov-b/warehouse-automation-source-of-truth-platform/releases/tag/v0.1.0
