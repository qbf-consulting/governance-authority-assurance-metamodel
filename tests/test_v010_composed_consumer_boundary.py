"""Adversarial composition of the candidate CLIs is not an enforcement point."""
import copy
import hashlib
import json
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "candidate/v0.10.0"


def cli(name, payload):
    run = subprocess.run([sys.executable, str(BASE / name)], input=json.dumps(payload),
                         text=True, capture_output=True, check=True)
    return json.loads(run.stdout)


def test_single_use_receipt_replay_and_revocation_across_real_clis():
    path = json.loads((BASE / "examples/authority-path.json").read_text())
    effect = json.loads((BASE / "examples/effect-binding.json").read_text())
    current = json.loads((BASE / "examples/unenforced-decision.json").read_text())
    receipt = effect["receipt"]
    effect["requestedEffect"] = {"id": "pay", "parameters": {"amount": "50"}}
    projection = json.dumps(effect["requestedEffect"], sort_keys=True, separators=(",", ":"),
                            ensure_ascii=False, allow_nan=False).encode("utf-8")
    receipt["effect"] = "pay"
    receipt["effectDigest"] = hashlib.sha256(projection).hexdigest()
    assert receipt["maxUses"] == 1
    path["at"] = current["at"]
    current["currentAuthority"] = copy.deepcopy(path["authority"])
    current["receipt"] = copy.deepcopy(receipt)

    def observe():
        return (cli("evaluate_authority_path.py", path),
                cli("check_unenforced_decision.py", current),
                cli("check_effect_binding.py", effect))

    first = observe()
    replay = observe()
    for result in first + replay:
        assert result["assessmentState"].startswith(("unverified-", "unauthenticated-"))
    assert [result["partialPathConsistent"] for result in (first[0], replay[0])] == [True, True]
    assert [result["unenforcedDecisionConsistent"] for result in (first[1], replay[1])] == [True, True]
    assert [result["effectBindingConsistent"] for result in (first[2], replay[2])] == [True, True]

    current["currentAuthority"]["status"] = "revoked"
    assert cli("check_unenforced_decision.py", current)["reason"] == "AUTHORITY_NO_LONGER_ACTIVE"
    assert cli("evaluate_authority_path.py", path)["partialPathConsistent"] is True
    assert cli("check_effect_binding.py", effect)["effectBindingConsistent"] is True


def test_no_clock_skew_input_makes_near_expiry_structural_positive_only():
    current = json.loads((BASE / "examples/unenforced-decision.json").read_text())
    current["at"] = "2026-12-10T12:19:59Z"
    current["statusObservedAt"] = current["at"]
    near_end = cli("check_unenforced_decision.py", current)
    assert near_end["unenforcedDecisionConsistent"] is True
    assert near_end["assessmentState"] == "unverified-current-status-and-receipt-only"

    current["at"] = current["receipt"]["validUntil"]
    current["statusObservedAt"] = current["at"]
    exact_end = cli("check_unenforced_decision.py", current)
    assert exact_end["unenforcedDecisionConsistent"] is False
    assert exact_end["reason"] == "EXPIRED_AT_ENFORCEMENT"


def test_descendant_propagation_and_unenforced_receipt_after_parent_revocation():
    path = json.loads((BASE / "examples/authority-path.json").read_text())
    current = json.loads((BASE / "examples/unenforced-decision.json").read_text())
    effect = json.loads((BASE / "examples/effect-binding.json").read_text())
    path["at"] = current["at"]
    for propagation in ("immediate", "explicit-review",
                        {"mode": "bounded-delay", "maxDelaySeconds": 60}):
        case = copy.deepcopy(path)
        case["delegation"]["propagation"] = propagation
        assert cli("evaluate_authority_path.py", case)["partialPathConsistent"] is True
        case["authority"]["status"] = "revoked"
        # A stale active child record does not restore the revoked parent.
        assert case["delegation"]["status"] == "active"
        assert cli("evaluate_authority_path.py", case)["reason"] == "INACTIVE_AUTHORITY"
        current["currentAuthority"] = copy.deepcopy(case["authority"])
        assert cli("check_unenforced_decision.py", current)["reason"] == "AUTHORITY_NO_LONGER_ACTIVE"
        # Effect matching alone cannot observe the changed parent or pending review.
        assert cli("check_effect_binding.py", effect)["effectBindingConsistent"] is True
    # An asserted exception in an extension cannot override either consumer's state gate.
    case["delegation"]["extensions"] = {"https://example.org/reviewException": True}
    current["receipt"]["extensions"] = {"https://example.org/reviewException": True}
    assert cli("evaluate_authority_path.py", case)["partialPathConsistent"] is False
    assert cli("check_unenforced_decision.py", current)["unenforcedDecisionConsistent"] is False
