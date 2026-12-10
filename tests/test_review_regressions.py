"""Regression probes for the v0.9.5 review's repository-controlled defects."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("value", ["yesterday-ish", "2026-12-10T12:00:00"])
def test_date_time_format_rejects_malformed_or_offsetless_values(value):
    schema = json.loads((ROOT / "schemas" / "authority.schema.json").read_text())
    example = json.loads((ROOT / "tests" / "behavioural-v2" / "authority-raw-active-valid.json").read_text())["input"]["authority"]
    assert Draft202012Validator(schema, format_checker=FormatChecker()).is_valid(example)
    example["effectiveFrom"] = value
    assert not FormatChecker().conforms(value, "date-time")
    assert not Draft202012Validator(schema, format_checker=FormatChecker()).is_valid(example)


def test_portable_claim_validator_rejects_invalid_issue_time(tmp_path):
    claim = json.loads((ROOT / "examples" / "assurance-composition" / "conformance-claim.json").read_text())
    claim["issuedAt"] = "yesterday-ish"
    file = tmp_path / "claim.json"
    file.write_text(json.dumps(claim))
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / "gaam.py"), "validate-claim", str(file)],
                            text=True, capture_output=True)
    assert result.returncode != 0
    report = json.loads(result.stdout)
    assert report["status"] == "fail"
    assert report["checks"][0]["id"] == "claim-schema"


@pytest.mark.parametrize("name,field", [
    ("decision-traceable-valid", "evidenceFresh"),
    ("decision-traceable-valid", "policyCurrent"),
    ("decision-traceable-valid", "receiptDigestMatches"),
    ("decision-traceable-valid", "replayed"),
    ("delegation-attenuated-valid", "parentActive"),
    ("delegation-attenuated-valid", "childWithinParentTime"),
    ("high-impact-remedy-valid", "noticeProvided"),
    ("high-impact-remedy-valid", "reviewIndependent"),
    ("high-impact-remedy-valid", "remedyStateChanged"),
])
def test_legacy_adapter_does_not_accept_omitted_checks(name, field):
    vector = json.loads((ROOT / "tests" / "behavioural" / (name + ".json")).read_text())
    original = subprocess.run([sys.executable, str(ROOT / "conformance-kit" / "reference_adapter.py")],
                              input=json.dumps(vector["input"]), text=True, capture_output=True, check=True)
    assert json.loads(original.stdout)["valid"] is True
    vector["input"].pop(field)
    missing = subprocess.run([sys.executable, str(ROOT / "conformance-kit" / "reference_adapter.py")],
                             input=json.dumps(vector["input"]), text=True, capture_output=True, check=True)
    assert json.loads(missing.stdout)["valid"] is False


@pytest.mark.parametrize("name,field,passing_value", [
    ("decision-stale-evidence-rejected", "evidenceFresh", True),
    ("decision-policy-superseded-rejected", "policyCurrent", True),
    ("decision-receipt-digest-mismatch-rejected", "receiptDigestMatches", True),
    ("decision-replay-rejected", "replayed", False),
    ("decision-unattributed-rejected", "accountableParty", "org:1"),
    ("decision-missing-evidence-rejected", "evidenceIds", ["e:1"]),
    ("delegation-amplification-rejected", "childEffects", ["read"]),
    ("delegation-depth-rejected", "depth", 2),
    ("delegation-cycle-rejected", "delegationEdges", []),
    ("delegation-parent-revoked-rejected", "parentActive", True),
    ("delegation-child-outlives-parent-rejected", "childWithinParentTime", True),
    ("high-impact-no-remedy-rejected", "remedyPath", True),
    ("high-impact-notice-missing-rejected", "noticeProvided", True),
    ("high-impact-review-not-independent-rejected", "reviewIndependent", True),
    ("appeal-record-without-state-change-rejected", "remedyStateChanged", True),
])
def test_named_negative_condition_is_decisive(name, field, passing_value):
    vector = json.loads((ROOT / "tests" / "behavioural" / (name + ".json")).read_text())
    assert vector["expectedValid"] is False

    def verdict(payload):
        result = subprocess.run([sys.executable, str(ROOT / "conformance-kit" / "reference_adapter.py")],
                                input=json.dumps(payload), text=True, capture_output=True, check=True)
        return json.loads(result.stdout)["valid"]

    assert verdict(vector["input"]) is False
    vector["input"][field] = passing_value
    assert verdict(vector["input"]) is True
