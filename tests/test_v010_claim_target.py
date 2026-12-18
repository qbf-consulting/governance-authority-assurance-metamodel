"""Profile claims cannot silently switch target or edition."""
import copy

from test_v010_schema_draft import validator


def claim():
    return {
        "id": "claim1", "type": "gaam-conformance-claim", "gaamVersion": "0.10.0",
        "profiles": ["gaam:profile:foundation:0.10.0"], "target": "framework",
        "level": "L1", "evidence": ["ev1"], "claimant": "claimant1", "issuedBy": "issuer1",
        "issuedAt": "2026-12-11T00:00:00Z", "applicableRequirements": ["GAAM-GF-001"],
        "assessmentMethod": "document review", "evaluator": "reviewer1",
        "exclusions": [], "evidenceLocation": "bundle1", "withdrawalMechanism": "status1",
        "limitations": [], "testSuiteVersion": "0.10.0-draft",
        "assessmentIndependence": "self", "status": "active", "dependencyClaims": [],
        "subjectId": "framework1", "reviewBy": "2026-12-12T00:00:00Z",
    }


def test_candidate_claim_rejects_unclaimable_or_unknown_target():
    v = validator("conformance-claim")
    x = claim()
    assert list(v.iter_errors(x)) == []
    for target in ("controlled-document", "not-a-target", "decision-receipt"):
        y = copy.deepcopy(x)
        y["target"] = target
        assert list(v.iter_errors(y))


def test_candidate_claim_rejects_historical_profile_and_unsupported_independence():
    v = validator("conformance-claim")
    x = claim()
    x["profiles"] = ["gaam:profile:foundation:0.9.0"]
    assert list(v.iter_errors(x))
    x = claim()
    x["level"] = "L4"
    assert list(v.iter_errors(x))
    x["assessmentIndependence"] = "independent"
    assert list(v.iter_errors(x)) == []


def test_missing_assessment_or_invalid_date_is_not_valid():
    v = validator("conformance-claim")
    for key in ("claimant", "applicableRequirements", "assessmentMethod", "evaluator",
                "exclusions", "evidenceLocation", "withdrawalMechanism"):
        x = claim()
        del x[key]
        assert list(v.iter_errors(x))
    x = claim()
    x["issuedAt"] = "2026-12-11T00:00:00"
    assert list(v.iter_errors(x))


def test_schema_alone_does_not_prove_profile_target_compatibility():
    x = claim()
    x["profiles"] = ["gaam:profile:agentic-systems:0.10.0"]
    x["dependencyClaims"] = [{"profile": "gaam:profile:foundation:0.10.0",
                              "target": "framework", "claimRef": "framework-claim1"}]
    x["governingFramework"] = "framework1"
    # A cross-record validator must compare the profile's target and dependency
    # closure. This deliberately passes shape validation and remains a gate.
    assert list(validator("conformance-claim").iter_errors(x)) == []


def test_nonfoundation_claim_requires_context_dependency_reference():
    v = validator("conformance-claim")
    x = claim()
    x["profiles"] = ["gaam:profile:agentic-systems:0.10.0"]
    assert list(v.iter_errors(x))
    x["dependencyClaims"] = [{"profile": "gaam:profile:foundation:0.10.0",
                              "target": "framework", "claimRef": "framework-claim1"}]
    x["target"] = "agent"
    x["subjectId"] = "agent1"
    x["governingFramework"] = "framework1"
    assert list(v.iter_errors(x)) == []
