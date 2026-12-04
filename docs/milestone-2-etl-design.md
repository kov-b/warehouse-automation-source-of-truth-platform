# WASP Milestone 2 ETL Design

## Layers

- **Raw (`data/raw`)**: validated source events partitioned by `ingestion_date`.
- **Bronze (`data/bronze/events.jsonl`)**: canonical event-level table, incremental merge by `event_id`.
- **Silver (`data/silver/events_clean.jsonl`)**: normalized event fields and derived quality columns.
- **Gold (`data/gold/daily_line_kpis.jsonl`)**: curated daily KPI aggregates by facility and line.

## Idempotency and retry safety

1. A manifest (`data/state/bronze_manifest.json`) stores `raw_file -> sha256`.
2. Incremental runs only process raw files with unseen or changed hashes.
3. Bronze and silver upsert by `event_id` to prevent duplicate rows on retries.
4. Gold is rebuilt deterministically from silver to guarantee stable aggregate outputs after reruns.

## Backfill

Backfill constrains processing to ingestion partitions:

```bash
scripts/backfill.sh START_DATE END_DATE
```

This allows orchestrators to replay historical windows without rewriting the full dataset history.
