"""Claim bundle checks reject unrelated, stale and substituted dependencies."""
import json
import subprocess
import sys
from pathlib import Path

from test_v010_claim_target import claim

CLI = Path(__file__).resolve().parents[1] / "candidate" / "v0.10.0" / "validate_claim.py"
AT = "2026-12-11T12:00:00Z"


def bundle():
    framework = claim()
    framework["id"] = "framework-claim1"
    agent = claim()
    agent.update({
        "id": "agent-claim1", "subjectId": "agent1", "target": "agent",
        "profiles": ["gaam:profile:agentic-systems:0.10.0"],
        "governingFramework": "framework1",
        "dependencyClaims": [{"profile": "gaam:profile:foundation:0.10.0",
                              "target": "framework", "claimRef": framework["id"]}],
    })
    return {"claim": agent, "dependencies": {framework["id"]: framework}, "at": AT}


def evaluate(data):
    result = subprocess.run([sys.executable, str(CLI)], input=json.dumps(data),
                            text=True, capture_output=True, check=True)
    return json.loads(result.stdout)


def test_distinct_agent_and_framework_claims_can_link_structurally():
    assert evaluate(bundle()) == {"structurallyConsistent": True, "errors": []}


def test_wrong_profile_target_and_unrelated_framework_rejected():
    data = bundle()
    data["claim"]["target"] = "framework"
    assert "PROFILE_TARGET_MISMATCH" in str(evaluate(data)["errors"])
    data = bundle()
    data["dependencies"]["framework-claim1"]["subjectId"] = "unrelated-framework"
    assert "UNRELATED_FRAMEWORK" in evaluate(data)["errors"]


def test_missing_substituted_or_stale_dependency_rejected():
    data = bundle()
    data["dependencies"] = {}
    assert "DEPENDENCY_MISSING" in str(evaluate(data)["errors"])
    data = bundle()
    data["dependencies"]["framework-claim1"]["id"] = "substituted-claim"
    assert "DEPENDENCY_MISSING" in str(evaluate(data)["errors"])
    data = bundle()
    data["dependencies"]["framework-claim1"]["reviewBy"] = "2026-12-11T11:59:59Z"
    assert "CLAIM_OUTSIDE_VALIDITY" in evaluate(data)["errors"]
    data = bundle()
    data["dependencies"]["framework-claim1"]["status"] = "withdrawn"
    assert "CLAIM_NOT_ACTIVE" in evaluate(data)["errors"]


def test_unknown_time_and_missing_dependency_declaration_fail():
    data = bundle()
    data["at"] = "2026-12-11T12:00:00"
    assert evaluate(data)["errors"] == ["INVALID_BUNDLE"]
    data = bundle()
    data["claim"]["dependencyClaims"] = []
    assert evaluate(data)["structurallyConsistent"] is False


def test_positive_result_is_not_substantive_assurance():
    data = bundle()
    data["claim"]["applicableRequirements"] = ["GAAM-GF-001"]
    data["claim"]["evidence"] = ["unverified-pointer"]
    # The comparator cannot establish issuer authenticity or requirement proof.
    assert evaluate(data)["structurallyConsistent"] is True
