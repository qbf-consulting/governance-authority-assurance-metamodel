"""Human-readable candidate fields can carry a bounded language and direction."""
import copy
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "candidate/v0.10.0/schemas"


def schema(name):
    return Draft202012Validator(json.loads((SCHEMAS / f"{name}.schema.json").read_text()),
                                format_checker=FormatChecker())


@pytest.mark.parametrize("name,field", [
    ("appeal", "grounds"), ("appeal", "interimProtection"),
    ("decision-receipt", "conditions"), ("assurance", "limitations"),
    ("delegation", "constraints"),
])
def test_localized_field_shape_and_legacy_string(name, field):
    item = schema(name).schema["properties"][field]["items"]
    checker = Draft202012Validator({"type": "array", "items": item,
                                  "$defs": schema(name).schema["$defs"]})
    assert checker.is_valid(["legacy string", {"value": "Notice", "lang": "en-IN", "dir": "ltr"}])
    for value in ({"value": "Notice"}, {"value": "Notice", "lang": "not a tag"},
                  {"value": "", "lang": "en"}, {"value": "Notice", "lang": "en", "dir": "sideways"},
                  {"value": "Notice", "lang": "en", "override": True}):
        assert not checker.is_valid([value])


def test_draft_notice_rule_is_mapped_but_not_claimed_verified():
    trace = json.loads((ROOT / "candidate/v0.10.0/requirement-traceability.json").read_text())
    row = next(r for r in trace["requirements"] if r["id"] == "GAAM-RED-010")
    assert "foundation" in row["profiles"]
    assert row["evidenceState"] == "not-established"
    assert row["gapIssue"] == 135


def test_full_appeal_consumer_accepts_localized_grounds_and_rejects_unlabelled_text():
    appeal = {"id": "appeal1", "type": "appeal", "decision": "decision1",
              "appellant": "person1", "grounds": [{"value": "Review requested", "lang": "en-IN"}],
              "reviewBody": "body1", "status": "submitted",
              "submittedAt": "2026-12-11T12:00:00Z"}
    assert schema("appeal").is_valid(appeal)
    appeal["grounds"][0].pop("lang")
    assert not schema("appeal").is_valid(appeal)
