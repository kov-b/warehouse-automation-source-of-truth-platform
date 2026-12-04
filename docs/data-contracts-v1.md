# WASP Data Contracts v1

This document defines the initial ingestion contract for warehouse automation events.

## Contract artifact

- Schema file: `contracts/raw_events.schema.json`
- Version: `v1`
- Format: JSON Schema draft 2020-12

## Required fields

- `event_id` (string)
- `event_ts` (RFC3339 date-time string)
- `facility_id` (string with `FC-` prefix pattern)
- `line_id` (string)
- `machine_id` (string)
- `event_type` (enum)
- `sku_id` (string)
- `units` (integer >= 0)
- `status` (enum)

## Optional fields

- `error_code` (string or null)
- `operator_id_hashed` (string or null)

## Governance notes

- `additionalProperties` is disabled to prevent silent schema drift.
- `operator_id_hashed` stores only a hashed identifier to avoid direct PII in raw records.
- Invalid records are excluded from raw-zone output and surfaced via ingestion logs.
