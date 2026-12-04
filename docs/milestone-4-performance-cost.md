# WASP Milestone 4: Performance and Cost Optimization

## Optimization changes shipped

1. **Execution strategy modes**
   - Added ETL execution mode flag: `--optimization-mode {baseline,optimized}`.
   - `baseline`: always reprocesses raw files and rebuilds curated layers.
   - `optimized`: uses file-hash manifest skip logic and avoids curated rebuilds when no new data arrives.

2. **Incremental partition/distribution simulation**
   - Raw partitions are ingested by `ingestion_date=*` directories.
   - Benchmark dataset generator creates multiple day partitions to mimic distributed partition pruning behavior.
   - Curated output rebuild is scoped to only changed inputs in optimized mode.

3. **Query/perf tuning tied to code**
   - Manifest skip logic in `src/wasp_pipeline/etl.py` reduces unnecessary scans and writes.
   - Curated transformation/re-aggregation runs only when new bronze rows are present (optimized mode).
   - Deterministic merge/upsert by `event_id` preserves idempotency while reducing duplicate compute.

## Benchmark outputs

- JSON benchmark result: `metrics/benchmark-m4.json`
- Repro command:
  - `make benchmark`
  - or `scripts/run_benchmark.sh 20000 4`

## Cost-per-million-rows estimate method

Used for relative comparison across execution strategies:

1. `runtime_hours = latency_seconds / 3600`
2. `run_cost_usd = runtime_hours * (vcpu_hour_usd + memory_hour_usd)`
3. `cost_per_million_rows = (run_cost_usd / rows_processed) * 1,000,000`

Constants used in benchmark script:
- `vcpu_hour_usd = 0.18`
- `memory_hour_usd = 0.04`

This is intentionally a transparent estimate model for benchmark comparison, not a production cloud bill.
