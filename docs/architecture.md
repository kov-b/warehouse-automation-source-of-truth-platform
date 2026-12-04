# WASP Milestone 1 Architecture

```mermaid
flowchart LR
  A[Source Systems\nTelemetry, Packaging Logs, Defect Events] --> B[Raw Landing\nJSONL]
  B --> C[Contract Validation\nJSON Schema v1]
  C --> D[Raw Zone Storage\nPartitioned by ingestion_date]
  D --> E[Future Milestone 2\nIncremental ETL/ELT]
  E --> F[Future Curated Models\nSource-of-Truth Datasets]
```

## Notes

- Milestone 1 implements raw ingestion and schema contract validation.
- Curated warehouse models and orchestration are intentionally deferred to Milestone 2+.
- Contract-first ingestion prevents malformed source records from entering trusted storage.
