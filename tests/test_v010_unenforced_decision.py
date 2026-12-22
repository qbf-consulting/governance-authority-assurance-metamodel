"""Issued receipts lose structural eligibility when authority changes before enforcement."""
import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location("unenforced", BASE / "check_unenforced_decision.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def sample():
    return json.loads((BASE / "examples/unenforced-decision.json").read_text())


def test_real_cli_result_is_never_authorization():
    run = subprocess.run([sys.executable, str(BASE / "check_unenforced_decision.py")],
                         input=json.dumps(sample()), text=True, capture_output=True, check=True)
    assert json.loads(run.stdout) == {
        "unenforcedDecisionConsistent": True,
        "reason": "CURRENT_STATE_STRUCTURALLY_CONSISTENT",
        "assessmentState": "unverified-current-status-and-receipt-only"}


def test_current_authority_missing_prohibition_declaration_fails_at_cli():
    bad = sample()
    del bad["currentAuthority"]["prohibitedEffects"]
    run = subprocess.run([sys.executable, str(BASE / "check_unenforced_decision.py")],
                         input=json.dumps(bad), text=True, capture_output=True, check=True)
    assert json.loads(run.stdout) == {
        "unenforcedDecisionConsistent": False, "reason": "INVALID_AUTHORITY",
        "assessmentState": "unverified-current-status-and-receipt-only"}


def test_receipt_can_carry_run013_context_without_making_it_authoritative():
    base = sample()
    context = {"decisionMaker": "decision-point-1", "delegation": ["d1"],
               "verification": ["verification-1"], "ruleVersions": ["rule-1@2"],
               "obligations": ["notify-reviewer"]}
    base["receipt"].update(context)
    run = subprocess.run([sys.executable, str(BASE / "check_unenforced_decision.py")],
                         input=json.dumps(base), text=True, capture_output=True, check=True)
    result = json.loads(run.stdout)
    assert result["unenforcedDecisionConsistent"] is True
    assert result["assessmentState"] == "unverified-current-status-and-receipt-only"
    for field, bad_value in (("decisionMaker", ""), ("delegation", []),
                             ("verification", [""]), ("ruleVersions", ["v1", "v1"]),
                             ("obligations", [7])):
        bad = copy.deepcopy(base)
        bad["receipt"][field] = bad_value
        run = subprocess.run([sys.executable, str(BASE / "check_unenforced_decision.py")],
                             input=json.dumps(bad), text=True, capture_output=True, check=True)
        assert json.loads(run.stdout)["reason"] == "INVALID_DECISION-RECEIPT"
    forged = copy.deepcopy(base)
    forged["receipt"]["verification"] = ["unverified-claim"]
    assert module.check(forged)["assessmentState"] == "unverified-current-status-and-receipt-only"


def test_agent_material_data_input_refs_are_structural_only_at_real_clis():
    base = sample()
    base["receipt"]["materialDataInputs"] = [
        {"ref": "purpose-scoped-input-1", "purpose": "payment-amount"}]
    for cli_name, key in (("check_unenforced_decision.py", "unenforcedDecisionConsistent"),
                          ("check_effect_binding.py", "effectBindingConsistent")):
        if cli_name == "check_effect_binding.py":
            effect = json.loads((BASE / "examples/effect-binding.json").read_text())
            effect["receipt"]["materialDataInputs"] = base["receipt"]["materialDataInputs"]
            payload = effect
        else:
            payload = base
        def invoke(value):
            run = subprocess.run([sys.executable, str(BASE / cli_name)],
                                 input=json.dumps(value), text=True, capture_output=True, check=True)
            return json.loads(run.stdout)
        result = invoke(payload)
        assert result[key] is True
        assert result["assessmentState"].startswith("unverified-")
        for bad_ref in ({"ref": "purpose-scoped-input-1", "purpose": "payment-amount",
                         "content": "confidential source text"},
                        {"ref": "purpose-scoped-input-1"}):
            bad = copy.deepcopy(payload)
            bad["receipt"]["materialDataInputs"] = [bad_ref]
            assert invoke(bad)[key] is False
        omitted = copy.deepcopy(payload)
        del omitted["receipt"]["materialDataInputs"]
        assert invoke(omitted)[key] is True  # Actor kind and materiality are not established.
        forged = copy.deepcopy(payload)
        forged["receipt"]["materialDataInputs"][0]["ref"] = "fabricated-reference"
        assert invoke(forged)[key] is True  # Reference authenticity is outside these CLIs.


def test_revoked_or_suspended_authority_does_not_use_old_receipt():
    for status in ("revoked", "suspended", "expired"):
        bad = sample()
        bad["currentAuthority"]["status"] = status
        assert module.check(bad)["reason"] == "AUTHORITY_NO_LONGER_ACTIVE"
    bad = sample()
    bad["currentAuthority"]["status"] = "revoked"
    bad["receipt"]["extensions"] = {"https://example.org/overrideRevocation": True}
    assert module.check(bad)["unenforcedDecisionConsistent"] is False


def test_missing_stale_future_and_exact_expiry_fail():
    base = sample()
    for change in (
        lambda p: p.pop("statusObservedAt"),
        lambda p: p.update(statusObservedAt="2026-12-10T12:10:00Z"),
        lambda p: p.update(statusObservedAt="2026-12-10T12:12:00Z"),
        lambda p: p.update(at="2026-12-10T12:20:00Z"),
        lambda p: p.update(maxStatusAgeSeconds=True),
        lambda p: p["receipt"].update(authority=["other"]),
    ):
        bad = copy.deepcopy(base)
        change(bad)
        assert module.check(bad)["unenforcedDecisionConsistent"] is False


def test_valid_observation_at_boundary_and_nonadmitting_outcome():
    good = sample()
    good["statusObservedAt"] = "2026-12-10T12:10:30Z"
    assert module.check(good)["unenforcedDecisionConsistent"] is True
    good["receipt"]["outcome"] = "route-for-review"
    assert module.check(good)["reason"] == "NON_ADMITTING_OUTCOME"


def test_authority_must_cover_decision_as_well_as_enforcement_at_cli():
    for start, expected in (
        ("2026-12-10T12:10:01Z", "AUTHORITY_NOT_VALID_AT_DECISION"),
        ("2026-12-10T12:10:00Z", "CURRENT_STATE_STRUCTURALLY_CONSISTENT"),
        ("2026-12-10T12:09:59Z", "CURRENT_STATE_STRUCTURALLY_CONSISTENT"),
    ):
        case = sample()
        case["currentAuthority"]["effectiveFrom"] = start
        run = subprocess.run([sys.executable, str(BASE / "check_unenforced_decision.py")],
                             input=json.dumps(case), text=True, capture_output=True, check=True)
        result = json.loads(run.stdout)
        assert result["reason"] == expected
        assert result["unenforcedDecisionConsistent"] is (expected == "CURRENT_STATE_STRUCTURALLY_CONSISTENT")
        assert result["assessmentState"] == "unverified-current-status-and-receipt-only"


def test_versioned_outcome_tokens_keep_admission_boundary():
    vocabulary = json.loads((BASE / "vocabularies/decision-outcomes.json").read_text())
    locally_consistent = {"permit"}
    for outcome in vocabulary["values"]:
        case = sample()
        case["receipt"]["outcome"] = outcome
        if outcome == "permit-with-conditions":
            case["receipt"]["conditions"] = ["approval-required"]
        result = module.check(case)
        assert result["unenforcedDecisionConsistent"] is (outcome in locally_consistent)
        if outcome == "permit-with-conditions":
            assert result["reason"] == "CONDITIONS_NOT_EVALUATED"
        if outcome == "restrict":
            assert result["reason"] == "RESTRICTION_NOT_EVALUATED"
        assert result["assessmentState"] == "unverified-current-status-and-receipt-only"
    case = sample()
    case["receipt"]["outcome"] = "allow"
    assert module.check(case)["reason"] == "INVALID_DECISION-RECEIPT"


def test_schema_valid_conditions_cannot_look_enforced_at_cli():
    for outcome, conditions, reason in (
        ("permit-with-conditions", ["approval-required"], "CONDITIONS_NOT_EVALUATED"),
        ("restrict", [], "RESTRICTION_NOT_EVALUATED"),
        ("permit", ["approval-required"], "CONDITIONS_NOT_EVALUATED"),
    ):
        case = sample()
        case["receipt"]["outcome"] = outcome
        case["receipt"]["conditions"] = conditions
        run = subprocess.run([sys.executable, str(BASE / "check_unenforced_decision.py")],
                             input=json.dumps(case), text=True, capture_output=True, check=True)
        assert json.loads(run.stdout) == {
            "unenforcedDecisionConsistent": False, "reason": reason,
            "assessmentState": "unverified-current-status-and-receipt-only"}


def test_nonadmitting_empty_references_are_explicit_at_cli():
    case = sample()
    case["receipt"].update(outcome="deny", evidence=[], assurance=[])
    assert module.check(case)["reason"] == "INVALID_DECISION-RECEIPT"
    case["receipt"]["reasonCodes"] += ["NO-EVIDENCE-REFERENCED", "NO-ASSURANCE-REFERENCED"]
    run = subprocess.run([sys.executable, str(BASE / "check_unenforced_decision.py")],
                         input=json.dumps(case), text=True, capture_output=True, check=True)
    assert json.loads(run.stdout)["reason"] == "NON_ADMITTING_OUTCOME"


def test_unverified_status_source_is_a_deliberate_false_success():
    forged = sample()
    forged["currentAuthority"]["issuer"] = "untrusted-forger"
    assert module.check(forged)["unenforcedDecisionConsistent"] is True
    assert module.check(forged)["assessmentState"] == "unverified-current-status-and-receipt-only"
