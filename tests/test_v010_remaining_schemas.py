"""Versioned candidate schemas cover remaining artifact families without authority claims."""
import copy
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"


def validator(name, base=BASE / "schemas"):
    schema = json.loads((base / f"{name}.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def authority():
    return {"id":"a1","type":"authority","gaamVersion":"0.10.0","authoritySource":"issuer-1",
            "issuer":"issuer-1","subject":"agent-1","permittedEffects":["purchase"],
            "prohibitedEffects":[],"obligations":[],"constraints":[],"scope":{},
            "structuredScope":{"effects":["purchase"]},"status":"active",
            "effectiveFrom":"2026-12-11T00:00:00Z","effectiveUntil":"2026-12-12T00:00:00Z",
            "revocationAuthority":"issuer-1",
            "accountableParties":["org-1"]}


def assurance():
    return {"id":"as1","type":"assurance","gaamVersion":"0.10.0","subject":"agent-1",
            "property":"security","criteria":["control-1"],"evaluator":"assessor-1",
            "method":"review","evidence":["e1"],"scope":{},"governanceContext":"f1",
            "status":"active","assessedAt":"2026-12-11T00:00:00Z",
            "validFrom":"2026-12-11T00:00:00Z","validUntil":"2026-12-12T00:00:00Z","limitations":[],
            "challengeRoute":"route-1"}


def envelope():
    return {"id":"env1","type":"runtime-envelope","gaamVersion":"0.10.0",
            "actor":"agent-1","principal":"org-1","frameworkId":"f1",
            "effectClass":"high-impact-payment","parameterDeclaration":"p1",
            "requestedEffect":"purchase","authority":["a1"],"policy":["policy1"],
            "evidence":[],"decisionPoint":"dp1"}


@pytest.mark.parametrize("name,sample,missing", [
    ("authority", authority, "structuredScope"),
    ("assurance", assurance, "gaamVersion"),
    ("runtime-envelope", envelope, "parameterDeclaration"),
])
def test_versioned_schema_rejects_missing_type_and_legacy(name, sample, missing):
    valid = sample()
    assert validator(name).is_valid(valid)
    assert not validator(name, ROOT / "schemas").is_valid(valid)
    bad = copy.deepcopy(valid)
    del bad[missing]
    assert not validator(name).is_valid(bad)
    bad = copy.deepcopy(valid)
    bad["type"] = "delegation"
    assert not validator(name).is_valid(bad)


def test_authority_scope_unknown_dimension_and_malformed_time_fail():
    good = authority()
    assert validator("authority").is_valid(good)
    for field in ("prohibitedEffects", "obligations", "constraints"):
        absent = copy.deepcopy(good)
        del absent[field]
        assert not validator("authority").is_valid(absent)
    bad = copy.deepcopy(good)
    del bad["effectiveUntil"]
    assert not validator("authority").is_valid(bad)
    bad = copy.deepcopy(good)
    bad["structuredScope"]["unknown"] = "allow-all"
    assert not validator("authority").is_valid(bad)
    bad = copy.deepcopy(good)
    bad["effectiveFrom"] = "yesterday-ish"
    assert not validator("authority").is_valid(bad)


def test_candidate_profile_manifest_and_historical_isolation():
    manifest = json.loads((BASE / "profiles/manifests/foundation.json").read_text())
    assert validator("profile-manifest").is_valid(manifest)
    old = copy.deepcopy(manifest)
    old["version"] = "0.9.0"
    old["id"] = "gaam:profile:foundation:0.9.0"
    assert not validator("profile-manifest").is_valid(old)
    bad = copy.deepcopy(manifest)
    bad["requirements"].append("not-an-id")
    assert not validator("profile-manifest").is_valid(bad)


def test_schema_valid_authority_is_not_authenticated_authority():
    forged = authority()
    forged["authoritySource"] = "unknown-unverified-issuer"
    assert validator("authority").is_valid(forged)
