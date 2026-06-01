from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from jsonschema import Draft202012Validator


SCHEMA_DIR = Path(__file__).parent / "schemas"


def load_schema(name: str) -> Dict[str, Any]:
    path = SCHEMA_DIR / name
    return json.loads(path.read_text(encoding="utf-8"))


def validate_event(event: Dict[str, Any]) -> List[str]:
    schema = load_schema("factory_event.schema.json")
    validator = Draft202012Validator(schema)
    return [error.message for error in sorted(validator.iter_errors(event), key=lambda err: list(err.path))]


def validate_triage(result: Dict[str, Any]) -> List[str]:
    schema = load_schema("triage_result.schema.json")
    validator = Draft202012Validator(schema)
    return [error.message for error in sorted(validator.iter_errors(result), key=lambda err: list(err.path))]


def validate_file(path: str | Path, kind: str = "event") -> Dict[str, Any]:
    target = Path(path)
    errors: List[Dict[str, Any]] = []
    valid = 0
    if kind == "triage":
        data = json.loads(target.read_text(encoding="utf-8"))
        err = validate_triage(data)
        return {"valid": not err, "valid_count": 1 if not err else 0, "error_count": len(err), "errors": err}
    with target.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            raw = line.strip()
            if not raw:
                continue
            try:
                event = json.loads(raw)
            except json.JSONDecodeError as exc:
                errors.append({"line": line_no, "error": str(exc)})
                continue
            event_errors = validate_event(event)
            if event_errors:
                errors.append({"line": line_no, "errors": event_errors})
            else:
                valid += 1
    return {"valid": not errors, "valid_count": valid, "error_count": len(errors), "errors": errors[:25]}
