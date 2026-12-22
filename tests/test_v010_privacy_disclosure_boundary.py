"""Schema-valid receipt views do not establish cross-context privacy."""
import copy
import json
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

BASE = Path(__file__).resolve().parents[1] / "candidate/v0.10.0"


def test_disclosed_receipts_remain_linkable_despite_schema_validity():
    schema = json.loads((BASE / "schemas/decision-receipt.schema.json").read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    first = json.loads((BASE / "examples/effect-binding.json").read_text())["receipt"]
    second = copy.deepcopy(first)
    second.update(id="r2", decision="d2", enforcementPoint="context-b",
                  principal="person-b-pseudonym", actor="agent-b")
    first.update(enforcementPoint="context-a", principal="person-a-pseudonym")
    for receipt in (first, second):
        assert validator.is_valid(receipt)
    assert first["principal"] != second["principal"]
    assert first["enforcementPoint"] != second["enforcementPoint"]
    # Distinct person labels still expose a shared evidence reference and effect/time tuple.
    assert first["evidence"] == second["evidence"]
    assert (first["effect"], first["decisionTime"]) == (second["effect"], second["decisionTime"])
    # The schema also accepts an overtly stable person identifier across both contexts.
    second["principal"] = first["principal"]
    assert validator.is_valid(second)


def test_receipt_consumer_does_not_establish_explanation_or_commitment():
    schema = json.loads((BASE / "schemas/decision-receipt.schema.json").read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    payload = json.loads((BASE / "examples/unenforced-decision.json").read_text())
    receipt = payload["receipt"]
    receipt.pop("reviewRoute", None)
    receipt["redactions"] = ["sha256:" + "a" * 64]
    assert validator.is_valid(receipt)
    run = subprocess.run([sys.executable, str(BASE / "check_unenforced_decision.py")],
                         input=json.dumps(payload), text=True, capture_output=True, check=True)
    result = json.loads(run.stdout)
    assert result["unenforcedDecisionConsistent"] is True
    assert result["assessmentState"] == "unverified-current-status-and-receipt-only"
    # No reviewer view or committed bytes, salt, verification or delivery were supplied.
    assert "reviewRoute" not in receipt
    assert receipt["redactions"] == ["sha256:" + "a" * 64]
