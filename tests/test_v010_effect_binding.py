"""Exercise the candidate effect comparator through its CLI and counterexamples."""
import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
spec = importlib.util.spec_from_file_location("binding", BASE / "check_effect_binding.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def sample():
    return json.loads((BASE / "examples/effect-binding.json").read_text())


def test_cli_binds_exact_effect_projection_without_authorization_claim():
    run = subprocess.run([sys.executable, str(BASE / "check_effect_binding.py")],
                         input=json.dumps(sample()), text=True, capture_output=True, check=True)
    assert json.loads(run.stdout) == {
        "effectBindingConsistent": True,
        "reason": "EFFECT_BYTES_STRUCTURALLY_CONSISTENT",
        "assessmentState": "unverified-receipt-and-replay-only"}


def test_changed_effect_target_and_missing_inputs_fail():
    for mutation, expected in (
        (lambda p: p["requestedEffect"]["parameters"].update(amount="501"), "EFFECT_DIGEST_MISMATCH"),
        (lambda p: p["requestedEffect"]["parameters"].update(recipient="vendor-b"), "EFFECT_DIGEST_MISMATCH"),
        (lambda p: p.update(enforcementPoint="ep2"), "TARGET_MISMATCH"),
        (lambda p: p["requestedEffect"].update(id="other"), "TARGET_MISMATCH"),
        (lambda p: p.pop("requestedEffect"), "MISSING_OR_UNKNOWN_INPUT"),
        (lambda p: p["receipt"].update(outcome="route-for-review"), "NON_ADMITTING_OUTCOME"),
    ):
        bad = copy.deepcopy(sample())
        mutation(bad)
        assert module.check(bad)["reason"] == expected


def test_cli_withholds_positive_for_unevaluated_conditions_and_restriction():
    for outcome, conditions, reason in (
        ("permit-with-conditions", ["approval-required"], "CONDITIONS_NOT_EVALUATED"),
        ("restrict", [], "RESTRICTION_NOT_EVALUATED"),
        ("permit", ["approval-required"], "CONDITIONS_NOT_EVALUATED"),
    ):
        case = sample()
        case["receipt"]["outcome"] = outcome
        case["receipt"]["conditions"] = conditions
        run = subprocess.run([sys.executable, str(BASE / "check_effect_binding.py")],
                             input=json.dumps(case), text=True, capture_output=True, check=True)
        assert json.loads(run.stdout) == {
            "effectBindingConsistent": False, "reason": reason,
            "assessmentState": "unverified-receipt-and-replay-only"}


def test_forged_consistent_receipt_is_deliberate_false_success():
    forged = sample()
    forged["receipt"]["integrity"]["digest"] = "f" * 64
    assert module.check(forged)["effectBindingConsistent"] is True
    assert module.check(forged)["assessmentState"] == "unverified-receipt-and-replay-only"


def test_numeric_effect_digest_matches_ecmascript_vector():
    # Independently calculated from recursively sorted JSON.stringify bytes.
    case = sample()
    case["requestedEffect"]["parameters"]["amount"] = 1.0
    case["receipt"]["effectDigest"] = (
        "42d8aba499564d81ec7c3c01750dc9e63fe8fe9d10bc449ebbc886b492c06af8")
    run = subprocess.run([sys.executable, str(BASE / "check_effect_binding.py")],
                         input=json.dumps(case), text=True, capture_output=True, check=True)
    assert json.loads(run.stdout) == {
        "effectBindingConsistent": True, "reason": "EFFECT_BYTES_STRUCTURALLY_CONSISTENT",
        "assessmentState": "unverified-receipt-and-replay-only"}
    case["requestedEffect"]["parameters"]["amount"] = 2
    assert module.check(case)["reason"] == "EFFECT_DIGEST_MISMATCH"


def test_effect_projection_vectors_and_invalid_inputs():
    vectors = json.loads((BASE / "examples/effect-digest-vectors.json").read_text())
    for vector in vectors["valid"]:
        case = sample()
        case["requestedEffect"] = vector["effect"]
        case["receipt"]["effect"] = vector["effect"]["id"]
        case["receipt"]["effectDigest"] = vector["sha256"]
        assert module.rfc8785.dumps(vector["effect"]).decode() == vector["canonical"]
        assert module.check(case)["effectBindingConsistent"] is True
    for raw in ("{\"receipt\":{},\"receipt\":{},\"requestedEffect\":{},\"enforcementPoint\":\"ep1\"}",
                "{\"receipt\":{},\"requestedEffect\":{\"id\":\"a\",\"parameters\":{\"x\":1,\"x\":2}},\"enforcementPoint\":\"ep1\"}",
                "{\"receipt\":{},\"requestedEffect\":{\"id\":\"a\",\"parameters\":{\"x\":NaN}},\"enforcementPoint\":\"ep1\"}"):
        run = subprocess.run([sys.executable, str(BASE / "check_effect_binding.py")],
                             input=raw, text=True, capture_output=True, check=True)
        assert json.loads(run.stdout)["reason"] == "INDETERMINATE"
    case = sample()
    case["requestedEffect"]["parameters"]["amount"] = 2**53 + 1
    assert module.check(case)["reason"] == "INVALID_EFFECT_PROJECTION"
    case = sample()
    case["receipt"]["effectDigest"] = case["receipt"]["effectDigest"].upper()
    assert module.check(case)["reason"] == "INVALID_RECEIPT"
