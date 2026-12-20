"""Raw single-hop authority input must not default absent state to permission."""
import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location("path", BASE / "evaluate_authority_path.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def sample():
    return json.loads((BASE / "examples/authority-path.json").read_text())


def test_raw_cli_result_is_explicitly_unauthenticated():
    run = subprocess.run([sys.executable, str(BASE / "evaluate_authority_path.py")],
                         input=json.dumps(sample()), text=True, capture_output=True, check=True)
    assert json.loads(run.stdout) == {
        "partialPathConsistent": True, "reason": "STRUCTURAL_SINGLE_HOP_MATCH",
        "assessmentState": "unauthenticated-artifact-comparison-only"}


def test_missing_or_mismatched_parent_and_status_fail():
    base = sample()
    for change in (
        lambda p: p.pop("authority"),
        lambda p: p["delegation"].update(parentAuthority="other"),
        lambda p: p["delegation"].update(delegator="other"),
        lambda p: p["authority"].update(status="revoked"),
        lambda p: p["delegation"].update(status="suspended"),
        lambda p: p["authority"].update(scope={"opaqueLimit":"vendor-a"}),
    ):
        bad = copy.deepcopy(base)
        change(bad)
        assert module.evaluate(bad)["partialPathConsistent"] is False


def test_omitted_prohibition_categories_cannot_mean_no_prohibition():
    base = sample()
    assert module.evaluate(base)["partialPathConsistent"] is True
    for field in ("prohibitedEffects", "obligations", "constraints"):
        bad = copy.deepcopy(base)
        del bad["authority"][field]
        result = module.evaluate(bad)
        assert result["partialPathConsistent"] is False
        assert result["reason"] == "INVALID_AUTHORITY"


def test_schema_valid_unevaluated_clauses_cannot_look_consistent_at_cli():
    for record, field in (("authority", "obligations"),
                          ("authority", "constraints"),
                          ("delegation", "constraints")):
        case = sample()
        case[record][field] = ["approval-required"]
        run = subprocess.run([sys.executable, str(BASE / "evaluate_authority_path.py")],
                             input=json.dumps(case), text=True, capture_output=True, check=True)
        assert json.loads(run.stdout) == {
            "partialPathConsistent": False,
            "reason": "UNEVALUATED_OBLIGATION_OR_CONSTRAINT",
            "assessmentState": "unauthenticated-artifact-comparison-only"}


def test_scope_and_effect_amplification_rejects_even_with_override_extension():
    base = sample()
    for change in (
        lambda p: p["delegation"]["structuredScope"]["valueCeiling"].update(amount="101"),
        lambda p: p["delegation"]["structuredScope"].update(resources=["vendor-a", "vendor-b"]),
        lambda p: p.update(effect="refund"),
        lambda p: p["authority"].update(prohibitedEffects=["pay"]),
    ):
        bad = copy.deepcopy(base)
        change(bad)
        bad["delegation"]["extensions"] = {"https://example.org/overrideScope": True}
        assert module.evaluate(bad)["partialPathConsistent"] is False


def test_time_boundaries_and_missing_end_fail_closed():
    base = sample()
    for at, expected in (("2026-12-10T12:05:00Z", True),
                         ("2026-12-10T12:30:00Z", False),
                         ("2026-12-10 12:10:00+00:00", False)):
        x = copy.deepcopy(base)
        x["at"] = at
        assert module.evaluate(x)["partialPathConsistent"] is expected
    bad = copy.deepcopy(base)
    del bad["authority"]["effectiveUntil"]
    assert module.evaluate(bad)["reason"] == "INVALID_AUTHORITY"
    bad = copy.deepcopy(base)
    bad["delegation"]["effectiveUntil"] = "2026-12-10T13:01:00Z"
    assert module.evaluate(bad)["partialPathConsistent"] is False


def test_structurally_consistent_forged_source_is_not_authorization():
    forged = sample()
    forged["authority"]["issuer"] = "untrusted-forger"
    assert module.evaluate(forged)["partialPathConsistent"] is True
    assert module.evaluate(forged)["assessmentState"] == "unauthenticated-artifact-comparison-only"


def test_explicit_review_does_not_keep_revoked_parent_active():
    case = sample()
    case["delegation"]["propagation"] = "explicit-review"
    case["authority"]["status"] = "revoked"
    assert module.evaluate(case)["partialPathConsistent"] is False
