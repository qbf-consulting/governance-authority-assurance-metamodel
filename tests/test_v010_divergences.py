"""Verify registered examples against the actual frozen and draft schemas."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
REGISTER = json.loads((ROOT / "candidate/v0.10.0/schema-text-divergences.json").read_text())


def test_historical_schema_text_conflicts_are_real_and_draft_fields_exist():
    for entry in REGISTER["entries"]:
        historical = json.loads((ROOT / entry["historicalSchema"]).read_text())
        candidate = json.loads((ROOT / entry["candidateSchema"]).read_text())
        field = entry["field"]
        assert historical["additionalProperties"] is False
        assert field not in historical["required"]
        assert field in candidate["properties"]
        assert field in candidate["required"]
        assert historical["$id"].endswith(f"/v{entry['historicalEdition']}/schemas/{Path(entry['historicalSchema']).name}")
        Draft202012Validator.check_schema(candidate)
        # Exercise both schemas, rather than inferring behavior from their keys.
        if field not in historical["properties"]:
            assert any(error.validator == "additionalProperties" for error in
                       Draft202012Validator(historical).iter_errors({field: "example"}))
        assert any(error.validator == "required" and field in error.message for error in
                   Draft202012Validator(candidate).iter_errors({}))
