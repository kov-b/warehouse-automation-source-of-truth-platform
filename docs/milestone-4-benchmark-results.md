# WASP Milestone 4 Benchmark Results

Source file: `metrics/benchmark-m4.json`
Dataset: `20,000` rows across `4` ingestion-date partitions.

## Before vs after summary

### First incremental run (data present)
- Baseline latency: **0.1946 sec**
- Optimized latency: **0.2025 sec**
- Observation: first-load latency is comparable (baseline slightly faster in this local run).

### Second no-change run (same inputs, retry-safe scenario)
- Baseline latency: **0.2965 sec**
- Optimized latency: **0.1246 sec**
- Measured speedup: **2.38x faster** in optimized mode.

### Skip behavior
- Baseline no-change run skipped files: **0**
- Optimized no-change run skipped files: **4** (all partitions)

## Cost estimate per million rows (method in milestone-4-performance-cost.md)

- Baseline first run: **$0.000595**
- Optimized first run: **$0.000619**
- Baseline second no-change run: **$0.000906**
- Optimized second no-change run: **$0.000381**

## Interpretation

The optimized strategy trades near-equal first-load performance for materially faster no-change retries by pruning unchanged partitions and skipping unnecessary curated rebuilds.
