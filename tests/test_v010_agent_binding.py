"""A versioned delegation must be bound to the supplied agent state, not just its name."""
import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location("binding", BASE / "check_agent_binding.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def sample():
    return json.loads((BASE / "examples/agent-binding.json").read_text())


def test_cli_compares_actual_records_without_authorization_verdict():
    run = subprocess.run([sys.executable, str(BASE / "check_agent_binding.py")],
                         input=json.dumps(sample()), text=True, capture_output=True, check=True)
    assert json.loads(run.stdout) == {
        "agentBindingConsistent": True, "reason": "ASSERTED_STATE_STRUCTURALLY_CONSISTENT",
        "assessmentState": "unverified-artifact-and-current-state-only"}


def test_schema_requires_agent_binding_and_does_not_allow_it_for_other_kinds():
    schema = json.loads((BASE / "schemas/delegation.schema.json").read_text())
    v = Draft202012Validator(schema, format_checker=FormatChecker())
    valid = sample()["delegation"]
    assert v.is_valid(valid)
    for change in (lambda p: p.pop("delegateKind"),
                   lambda p: p.pop("delegateStateDigest"),
                   lambda p: p.update(delegateKind="unknown"),
                   lambda p: p.update(delegateKind="person")):
        bad = copy.deepcopy(valid)
        change(bad)
        assert not v.is_valid(bad)
    person = copy.deepcopy(valid)
    person.update(delegate="person1", delegateKind="person")
    person.pop("delegateStateDigest")
    assert v.is_valid(person)
    frozen = json.loads((ROOT / "schemas/delegation.schema.json").read_text())
    historical = {"id": "d", "type": "delegation", "parentAuthority": "a",
                  "delegator": "principal", "delegate": "agent", "delegatedScope": {},
                  "redelegation": "prohibited", "status": "active",
                  "effectiveFrom": "2026-01-01T00:00:00Z", "propagation": "bounded-delay"}
    assert Draft202012Validator(frozen, format_checker=FormatChecker()).is_valid(historical)
    assert not v.is_valid(historical)


def test_mismatch_material_change_and_substitution_fail():
    for change, reason in (
        (lambda p: p["agentIdentity"].update(stateDigest="d" * 64), "MATERIAL_STATE_MISMATCH"),
        (lambda p: p["agentIdentity"].update(id="agent2"), "DELEGATE_IDENTITY_MISMATCH"),
        (lambda p: p["delegation"].update(status="suspended"), "INACTIVE_OR_REAUTHORISATION_REQUIRED"),
        (lambda p: p["agentIdentity"].update(status="revoked"), "INACTIVE_OR_REAUTHORISATION_REQUIRED"),
        (lambda p: p.pop("agentIdentity"), "MISSING_OR_UNKNOWN_INPUT"),
    ):
        bad = copy.deepcopy(sample())
        change(bad)
        assert module.check(bad)["reason"] == reason


def test_cli_rejects_empty_or_reversed_asserted_intervals():
    for record, end in (("delegation", "2026-12-10T12:05:00Z"),
                        ("delegation", "2026-12-10T17:34:59+05:30"),
                        ("agentIdentity", "2026-12-10T12:04:59Z")):
        bad = sample()
        if record == "agentIdentity":
            bad[record]["effectiveFrom"] = "2026-12-10T12:05:00Z"
        bad[record]["effectiveUntil"] = end
        schema = json.loads((BASE / f"schemas/{'delegation' if record == 'delegation' else 'agent-governance-identity'}.schema.json").read_text())
        assert Draft202012Validator(schema, format_checker=FormatChecker()).is_valid(bad[record])
        run = subprocess.run([sys.executable, str(BASE / "check_agent_binding.py")],
                             input=json.dumps(bad), text=True, capture_output=True, check=True)
        assert json.loads(run.stdout)["reason"] == "INVALID_EFFECTIVE_INTERVAL"
    valid = sample()
    valid["delegation"]["effectiveUntil"] = "2026-12-10T17:35:01+05:30"
    assert module.check(valid)["agentBindingConsistent"] is True


def test_forged_matching_state_is_a_deliberate_false_success():
    forged = sample()
    forged["agentIdentity"]["modelVersion"] = "untrusted-change"
    assert module.check(forged)["agentBindingConsistent"] is True
    assert module.check(forged)["assessmentState"] == "unverified-artifact-and-current-state-only"
