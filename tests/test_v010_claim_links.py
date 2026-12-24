"""Claim bundle checks reject unrelated, stale and substituted dependencies."""
import json
import copy
import shutil
import subprocess
import sys
from pathlib import Path

from test_v010_claim_target import claim
from test_v010_schema_draft import validator

CLI = Path(__file__).resolve().parents[1] / "candidate" / "v0.10.0" / "validate_claim.py"
AT = "2026-12-11T12:00:00Z"


def bundle():
    framework = claim()
    framework["id"] = "framework-claim1"
    framework["applicableRequirements"] = requirements("foundation")
    agent = claim()
    agent.update({
        "id": "agent-claim1", "subjectId": "agent1", "target": "agent",
        "profiles": ["gaam:profile:agentic-systems:0.10.0"],
        "governingFramework": "framework1",
        "applicableRequirements": requirements("agentic-systems"),
        "dependencyClaims": [{"profile": "gaam:profile:foundation:0.10.0",
                              "target": "framework", "claimRef": framework["id"]}],
    })
    return {"claim": agent, "dependencies": {framework["id"]: framework}, "at": AT}


def requirements(slug):
    root = CLI.parent / "profiles/manifests"
    return json.loads((root / f"{slug}.json").read_text())["requirements"]


def evaluate(data):
    result = subprocess.run([sys.executable, str(CLI)], input=json.dumps(data),
                            text=True, capture_output=True, check=True)
    return json.loads(result.stdout)


def test_distinct_agent_and_framework_claims_can_link_structurally():
    assert evaluate(bundle()) == {"structurallyConsistent": True, "errors": [], "assessmentState": "author-side-structure-only"}


def test_claimant_is_required_separately_from_issuer_in_claim_bundle():
    data = bundle()
    data["claim"]["claimant"] = "agent-operator"
    data["claim"]["issuedBy"] = "assessment-service"
    assert evaluate(data)["structurallyConsistent"] is True
    del data["claim"]["claimant"]
    assert evaluate(data)["structurallyConsistent"] is False
    data = bundle()
    del data["dependencies"]["framework-claim1"]["claimant"]
    assert evaluate(data)["structurallyConsistent"] is False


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


def test_manifest_requirement_omission_extra_and_unpermitted_exclusion_fail():
    data = bundle()
    data["claim"]["applicableRequirements"] = ["GAAM-GF-001"]
    assert validator("conformance-claim").is_valid(data["claim"])
    assert "CLAIM_REQUIREMENT_SET_MISMATCH" in evaluate(data)["errors"]


    data = bundle()
    data["claim"]["applicableRequirements"].append("GAAM-GF-001")
    assert "CLAIM_REQUIREMENT_SET_MISMATCH" in evaluate(data)["errors"]
    data = bundle()
    data["claim"]["exclusions"] = [data["claim"]["applicableRequirements"][0]]
    assert "UNPERMITTED_EXCLUSION" in evaluate(data)["errors"]
    data = bundle()
    data["dependencies"]["framework-claim1"]["applicableRequirements"] = ["GAAM-GF-001"]
    assert "CLAIM_REQUIREMENT_SET_MISMATCH" in evaluate(data)["errors"]


def test_same_version_manifest_exclusion_override_fails_at_claim_cli(tmp_path):
    source = CLI.parent
    candidate = tmp_path / "candidate"
    shutil.copytree(source, candidate)
    manifest_path = candidate / "profiles/manifests/agentic-systems.json"
    manifest = json.loads(manifest_path.read_text())
    omitted = "GAAM-AGT-023"
    manifest["permittedExclusions"] = [omitted]
    manifest_path.write_text(json.dumps(manifest))
    data = bundle()
    data["claim"]["exclusions"] = [omitted]
    data["claim"]["applicableRequirements"].remove(omitted)
    run = subprocess.run([sys.executable, str(candidate / "validate_claim.py")],
                         input=json.dumps(data), text=True, capture_output=True, check=True)
    assert json.loads(run.stdout) == {
        "structurallyConsistent": False, "errors": ["MANIFEST_CONTRACT_INVALID"],
        "assessmentState": "author-side-structure-only"}


def test_same_version_manifest_requirement_substitution_fails_at_claim_cli(tmp_path):
    candidate = tmp_path / "candidate"
    shutil.copytree(CLI.parent, candidate)
    manifest_path = candidate / "profiles/manifests/agentic-systems.json"
    manifest = json.loads(manifest_path.read_text())
    omitted = "GAAM-AGT-023"
    manifest["requirements"].remove(omitted)
    manifest_path.write_text(json.dumps(manifest))
    data = bundle()
    data["claim"]["applicableRequirements"].remove(omitted)
    for duplicate in (False, True):
        shadow = candidate / "profiles/manifests/zz-shadow.json"
        if duplicate:
            shadow.write_text(json.dumps(manifest))
        run = subprocess.run([sys.executable, str(candidate / "validate_claim.py")],
                             input=json.dumps(data), text=True, capture_output=True, check=True)
        assert json.loads(run.stdout) == {
            "structurallyConsistent": False, "errors": ["MANIFEST_CONTRACT_INVALID"],
            "assessmentState": "author-side-structure-only"}


def test_same_version_manifest_cannot_suppress_foundation_dependency(tmp_path):
    candidate = tmp_path / "candidate"
    shutil.copytree(CLI.parent, candidate)
    manifest_path = candidate / "profiles/manifests/agentic-systems.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["dependencies"] = []  # Schema-valid, but a same-version contract substitution.
    manifest_path.write_text(json.dumps(manifest))
    data = bundle()
    data["claim"]["dependencyClaims"] = []
    run = subprocess.run([sys.executable, str(candidate / "validate_claim.py")],
                         input=json.dumps(data), text=True, capture_output=True, check=True)
    assert json.loads(run.stdout) == {
        "structurallyConsistent": False, "errors": ["MANIFEST_CONTRACT_INVALID"],
        "assessmentState": "author-side-structure-only"}


def test_complete_mapping_still_does_not_prove_requirement_evidence():
    data = bundle()
    data["claim"]["evidence"] = ["unverified-pointer"]
    # The comparator checks declared coverage and links, not the truth of evidence.
    assert evaluate(data)["structurallyConsistent"] is True


def test_structural_claim_and_outcome_do_not_compose_into_effect_admission():
    data = bundle()
    data["dependencies"]["framework-claim1"]["issuedBy"] = "untrusted-issuer"
    data["dependencies"]["framework-claim1"]["evidence"] = ["fabricated-pointer"]
    assert evaluate(data) == {"structurallyConsistent": True, "errors": [], "assessmentState": "author-side-structure-only"}
    sample = json.loads((CLI.parent / "examples/effect-binding.json").read_text())
    for outcome, conditions, reason in (
        ("deny", [], "NON_ADMITTING_OUTCOME"),
        ("permit-with-conditions", ["approval-required"], "CONDITIONS_NOT_EVALUATED"),
        ("restrict", [], "RESTRICTION_NOT_EVALUATED"),
    ):
        effect = copy.deepcopy(sample)
        effect["receipt"].update(outcome=outcome, conditions=conditions)
        run = subprocess.run([sys.executable, str(CLI.parent / "check_effect_binding.py")],
                             input=json.dumps(effect), text=True, capture_output=True, check=True)
        result = json.loads(run.stdout)
        assert result["effectBindingConsistent"] is False
        assert result["reason"] == reason
    # A forged active claim and an unconditional matching receipt remain structurally positive.
    run = subprocess.run([sys.executable, str(CLI.parent / "check_effect_binding.py")],
                         input=json.dumps(sample), text=True, capture_output=True, check=True)
    assert json.loads(run.stdout)["effectBindingConsistent"] is True
    assert json.loads(run.stdout)["assessmentState"] == "unverified-receipt-and-replay-only"


def test_declared_dependency_level_bounds_claim_level_at_cli():
    data = bundle()
    data["claim"]["level"] = "L2"
    assert validator("conformance-claim").is_valid(data["claim"])
    assert "DEPENDENCY_LEVEL_FLOOR: gaam:profile:foundation:0.10.0" in evaluate(data)["errors"]
    data["dependencies"]["framework-claim1"]["level"] = "L2"
    assert evaluate(data) == {"structurallyConsistent": True, "errors": [], "assessmentState": "author-side-structure-only"}
    data["dependencies"]["framework-claim1"]["level"] = "L3"
    assert evaluate(data) == {"structurallyConsistent": True, "errors": [], "assessmentState": "author-side-structure-only"}
    data["dependencies"]["framework-claim1"]["level"] = "L0"
    assert "DEPENDENCY_LEVEL_FLOOR: gaam:profile:foundation:0.10.0" in evaluate(data)["errors"]
    data["claim"]["level"] = "L1"
    data["dependencies"]["framework-claim1"]["level"] = "L1"
    data["dependencies"]["framework-claim1"]["evidence"] = ["unverified-pointer"]
    assert evaluate(data)["structurallyConsistent"] is True  # Level labels and pointers are not assessed evidence.
