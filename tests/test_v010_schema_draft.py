"""Candidate structure tests; a schema-valid artifact is not an authorised effect."""
import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1] / "candidate" / "v0.10.0" / "schemas"
NOW = "2026-12-10T12:00:00Z"
LATER = "2026-12-10T12:05:00Z"


def validator(name):
    schema = json.loads((ROOT / f"{name}.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def delegation():
    return {
        "id": "d1", "type": "delegation", "parentAuthority": "a1",
        "delegator": "p1", "delegate": "agent1", "delegateKind": "agent",
        "delegateStateDigest": "c" * 64, "originatingPrincipal": "p1",
        "delegatedScope": {}, "structuredScope": {"effects": ["pay"]},
        "redelegation": "prohibited", "status": "active", "effectiveFrom": NOW,
        "effectiveUntil": LATER, "propagation": "immediate",
        "accountableParties": ["p1"], "acceptance": {"by": "agent1", "at": NOW},
    }


def receipt():
    return {
        "id": "r1", "type": "decision-receipt", "decision": "decision1",
        "authority": ["a1"], "policy": ["p1"], "policyVersions": ["p1@2"],
        "evidence": ["e1"], "assurance": ["s1"], "outcome": "permit",
        "decisionTime": NOW, "enforcementPoint": "ep1", "accountableParty": "p1",
        "effect": "pay-vendor", "effectDigest": "a" * 64, "validUntil": LATER,
        "maxUses": 1, "nonce": "n1", "actor": "agent1", "principal": "p1",
        "conditions": [],
        "reasonCodes": ["AUTHORIZED"], "statusChecks": [{"source": "a1", "checkedAt": NOW}],
        "integrity": {"alg": "sha-256", "canonicalization": "RFC8785", "digest": "b" * 64},
    }


def test_assurance_time_and_bounded_validity_are_explicit():
    candidate = validator("assurance")
    assertion = {
        "id": "as1", "type": "assurance", "subject": "agent1", "property": "tool-scope",
        "criteria": ["criterion1"], "evaluator": "reviewer1", "method": "review",
        "evidence": ["ev1"], "scope": {}, "governanceContext": "framework1",
        "status": "active", "assessedAt": NOW, "validFrom": NOW,
        "validUntil": LATER, "limitations": [], "challengeRoute": "review1",
        "gaamVersion": "0.10.0",
    }
    assert candidate.is_valid(assertion)
    for field in ("assessedAt", "validUntil"):
        bad = copy.deepcopy(assertion)
        del bad[field]
        assert not candidate.is_valid(bad)
    bad = copy.deepcopy(assertion)
    bad["assessedAt"] = "no-time"
    assert not candidate.is_valid(bad)
    historical = json.loads((ROOT.parents[2] / "schemas/assurance.schema.json").read_text())
    old = {key: assertion[key] for key in historical["required"] if key in assertion}
    assert Draft202012Validator(historical, format_checker=FormatChecker()).is_valid(old)


def test_delegation_rejects_unbounded_or_unaccepted_active_authority():
    v = validator("delegation")
    valid = delegation()
    assert list(v.iter_errors(valid)) == []
    for key in ("originatingPrincipal", "effectiveUntil", "acceptance"):
        x = copy.deepcopy(valid)
        del x[key]
        assert list(v.iter_errors(x))
    x = copy.deepcopy(valid)
    x["terminationConditions"] = ["completed"]
    del x["effectiveUntil"]
    assert list(v.iter_errors(x)) == []


def test_bounded_propagation_and_unknown_scope_fail_structurally():
    v = validator("delegation")
    valid = delegation()
    for propagation in ("bounded-delay", {"mode": "bounded-delay"}):
        x = copy.deepcopy(valid)
        x["propagation"] = propagation
        assert list(v.iter_errors(x))
    x = copy.deepcopy(valid)
    x["propagation"] = {"mode": "bounded-delay", "maxDelaySeconds": 30}
    assert list(v.iter_errors(x)) == []
    x["structuredScope"]["overrideScope"] = True
    assert list(v.iter_errors(x))
    x = delegation()
    x["structuredScope"]["valueCeiling"] = {"amount": 0.1, "currency": "USD"}
    assert list(v.iter_errors(x))


def test_permit_binding_and_conditions_cannot_be_omitted():
    v = validator("decision-receipt")
    valid = receipt()
    assert list(v.iter_errors(valid)) == []
    for key in ("effectDigest", "validUntil", "maxUses", "nonce", "statusChecks", "policyVersions", "integrity", "conditions"):
        x = copy.deepcopy(valid)
        del x[key]
        assert list(v.iter_errors(x))
    x = copy.deepcopy(valid)
    x["outcome"] = "permit-with-conditions"
    assert list(v.iter_errors(x))
    x["conditions"] = ["approval-recorded"]
    assert list(v.iter_errors(x)) == []


def test_invalid_times_and_claimed_empty_evidence_fail():
    v = validator("decision-receipt")
    valid = receipt()
    for key, value in (("validUntil", "2026-12-10T12:05:00"),
                       ("decisionTime", "yesterday-ish"), ("evidence", [])):
        x = copy.deepcopy(valid)
        x[key] = value
        assert list(v.iter_errors(x))


def test_nonadmitting_empty_references_require_distinct_disclosure_codes():
    v = validator("decision-receipt")
    denied = receipt()
    denied["outcome"] = "deny"
    denied["evidence"] = []
    denied["assurance"] = []
    assert list(v.iter_errors(denied))
    denied["reasonCodes"] += ["NO-EVIDENCE-REFERENCED"]
    assert list(v.iter_errors(denied))  # Assurance omission remains unexplained.
    denied["reasonCodes"] += ["NO-ASSURANCE-REFERENCED"]
    assert list(v.iter_errors(denied)) == []
    denied["outcome"] = "permit"
    assert list(v.iter_errors(denied))  # Disclosure codes cannot waive admission references.


def test_schema_does_not_claim_to_verify_replay_or_digest():
    v = validator("decision-receipt")
    x = receipt()
    x["effect"] = "different-vendor"
    # Application-level digest verification and atomic use counting remain gates.
    assert list(v.iter_errors(x)) == []


def test_run013_optional_context_is_distinct_from_required_receipt_contents():
    current = validator("decision-receipt")
    old = json.loads((ROOT.parents[2] / "schemas/decision-receipt.schema.json").read_text())
    basic = receipt()
    assert current.is_valid(basic)
    enriched = copy.deepcopy(basic)
    enriched.update(decisionMaker="dp1", delegation=["d1"], verification=["check1"],
                    ruleVersions=["rule1@2"], obligations=["notify1"])
    assert current.is_valid(enriched)
    assert not Draft202012Validator(old, format_checker=FormatChecker()).is_valid(enriched)


def test_extensions_are_namespaced_data_without_core_override():
    for name, artifact in (("delegation", delegation()), ("decision-receipt", receipt())):
        v = validator(name)
        artifact["extensions"] = {"https://example.org/gaam/overrideScope": True}
        assert list(v.iter_errors(artifact)) == []
        artifact["extensions"] = {"overrideScope": True}
        assert list(v.iter_errors(artifact))
        artifact["extensions"] = {"https://example.org/gaam/overrideScope": True}
        artifact["unknownCoreField"] = True
        assert list(v.iter_errors(artifact))
    x = receipt()
    x["extensions"] = {"https://example.org/gaam/outcome": "permit"}
    x["outcome"] = "deny"
    assert list(validator("decision-receipt").iter_errors(x)) == []
    assert x["outcome"] == "deny"  # An extension cannot rewrite the core outcome.
