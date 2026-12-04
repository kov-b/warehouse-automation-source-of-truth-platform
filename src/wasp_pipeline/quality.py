from typing import Dict, List, Tuple

from jsonschema import Draft202012Validator


def _count_missing_required_fields(rows: List[dict], required_fields: List[str]) -> Tuple[int, Dict[str, int]]:
    missing_by_field = {field: 0 for field in required_fields}
    missing_rows = 0
    for row in rows:
        row_missing = False
        for field in required_fields:
            value = row.get(field)
            if value is None or value == "":
                missing_by_field[field] += 1
                row_missing = True
        if row_missing:
            missing_rows += 1
    return missing_rows, missing_by_field


def _count_duplicate_event_ids(rows: List[dict]) -> int:
    seen = set()
    duplicates = 0
    for row in rows:
        event_id = row.get("event_id")
        if event_id in seen:
            duplicates += 1
        else:
            seen.add(event_id)
    return duplicates


def _schema_validation_summary(rows: List[dict], validator: Draft202012Validator) -> Dict:
    error_count = 0
    valid_count = 0
    for row in rows:
        schema_row = dict(row)
        schema_row.pop("ingestion_date", None)
        errors = list(validator.iter_errors(schema_row))
        if errors:
            error_count += 1
        else:
            valid_count += 1
    return {
        "validated_rows": len(rows),
        "valid_rows": valid_count,
        "invalid_rows": error_count,
    }


def run_quality_checks(
    incoming_rows: List[dict],
    bronze_rows: List[dict],
    silver_rows: List[dict],
    raw_schema_validator: Draft202012Validator,
) -> Dict:
    required_silver_fields = [
        "event_id",
        "event_ts",
        "event_date",
        "facility_id",
        "line_id",
        "machine_id",
        "event_type",
        "units",
        "status",
    ]
    missing_rows, missing_by_field = _count_missing_required_fields(silver_rows, required_silver_fields)
    duplicate_event_ids_incoming = _count_duplicate_event_ids(incoming_rows)
    duplicate_event_ids_bronze = _count_duplicate_event_ids(bronze_rows)
    duplicate_event_ids_silver = _count_duplicate_event_ids(silver_rows)
    schema_summary = _schema_validation_summary(bronze_rows, raw_schema_validator)

    checks = {
        "completeness": {
            "failed": missing_rows > 0,
            "missing_rows": missing_rows,
            "missing_by_field": missing_by_field,
        },
        "uniqueness_event_id": {
            "failed": (
                duplicate_event_ids_incoming > 0
                or duplicate_event_ids_bronze > 0
                or duplicate_event_ids_silver > 0
            ),
            "duplicate_event_ids_incoming": duplicate_event_ids_incoming,
            "duplicate_event_ids_bronze": duplicate_event_ids_bronze,
            "duplicate_event_ids_silver": duplicate_event_ids_silver,
        },
        "schema_validation": {
            "failed": schema_summary["invalid_rows"] > 0,
            **schema_summary,
        },
    }
    failed_checks = [name for name, payload in checks.items() if payload["failed"]]
    return {
        "status": "failed" if failed_checks else "passed",
        "failed_checks": failed_checks,
        "checks": checks,
    }
