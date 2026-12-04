import json
from pathlib import Path
from typing import Any, Dict

from jsonschema import Draft202012Validator


def load_schema(schema_path: Path) -> Dict[str, Any]:
    with schema_path.open("r", encoding="utf-8") as schema_file:
        return json.load(schema_file)


def build_validator(schema_path: Path) -> Draft202012Validator:
    schema = load_schema(schema_path)
    return Draft202012Validator(schema)
