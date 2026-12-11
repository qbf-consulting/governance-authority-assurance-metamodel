"""Candidate traceability must expose missing executable evidence."""
import copy
import csv
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("trace", ROOT / "scripts" / "generate_v010_traceability.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def inputs():
    with module.FROZEN.open(newline="", encoding="utf-8") as file:
        prior = list(csv.DictReader(file))
    manifests = {p.stem: json.loads(p.read_text()) for p in (module.BASE / "profiles" / "manifests").glob("*.json")}
    return module.SOURCE.read_text(), prior, manifests


def test_candidate_catalogue_matches_draft_and_does_not_claim_verification():
    data = module.build(*inputs())
    assert len(data["requirements"]) == 204
    assert data["testableWithoutExecutableReference"] >= 13
    assert all(not row["requirementSpecificallyVerified"] for row in data["requirements"])
    time = next(row for row in data["requirements"] if row["id"] == "GAAM-TIME-003")
    assert time["evidenceState"] == "not-established"
    assert time["gapIssue"] == 135
    assert json.loads(module.OUTPUT.read_text()) == data


def test_missing_or_unclassified_candidate_requirement_fails():
    text, prior, manifests = inputs()
    with pytest.raises(ValueError, match="undispositioned candidate IDs"):
        module.build(text.replace("**GAAM-TIME-003:**", "**GAAM-TIME-999:**"), prior, manifests)
    altered = copy.deepcopy(manifests)
    altered["foundation"]["requirements"].remove("GAAM-TIME-003")
    with pytest.raises(ValueError, match="profile mapping differs"):
        module.build(text, prior, altered)


def test_referenced_fixture_is_not_mistaken_for_specific_verification():
    data = module.build(*inputs())
    row = next(r for r in data["requirements"] if r["associatedTestReferences"])
    assert row["evidenceState"] == "reference-only"
    assert row["requirementSpecificallyVerified"] is False


def test_enumerated_claim_contents_are_retained_in_catalogue():
    data = module.build(*inputs())
    row = next(r for r in data["requirements"] if r["id"] == "GAAM-CONF-007")
    assert "subject identifier" in row["wording"]
    assert "withdrawal mechanism" in row["wording"]


def test_compound_requirement_is_atomic_and_language_guidance_is_distinct():
    data = module.build(*inputs())
    rows = {row["id"]: row for row in data["requirements"]}
    assert "SHOULD" not in rows["GAAM-GF-004"]["wording"]
    assert "RFC 5646" in rows["GAAM-GF-025"]["wording"]
    assert "foundation" in rows["GAAM-GF-025"]["profiles"]
    assert "missing element fails the whole requirement" in module.SOURCE.read_text()
