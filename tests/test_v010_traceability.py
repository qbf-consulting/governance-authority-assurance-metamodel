"""Candidate traceability must expose missing executable evidence."""
import copy
import csv
import importlib.util
import json
import re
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
    assert len(data["requirements"]) == 280
    assert data["testableWithoutExecutableReference"] >= 13
    assert all(not row["requirementSpecificallyVerified"] for row in data["requirements"])
    time = next(row for row in data["requirements"] if row["id"] == "GAAM-TIME-003")
    assert time["evidenceState"] == "not-established"
    assert time["gapIssue"] == 135
    assert json.loads(module.OUTPUT.read_text()) == data


def test_privacy_obligations_are_mapped_but_not_mistaken_for_verified_disclosure():
    text, prior, manifests = inputs()
    rows = {row["id"]: row for row in module.build(text, prior, manifests)["requirements"]}
    for rid in ("GAAM-PRIV-003", "GAAM-PRIV-004", "GAAM-PRIV-005", "GAAM-RED-009"):
        assert "foundation" in rows[rid]["profiles"]
        assert rows[rid]["evidenceState"] == "not-established"
        assert rows[rid]["gapIssue"] == 135
    assert "high-impact-systems" in rows["GAAM-PRIV-004"]["profiles"]
    altered = copy.deepcopy(manifests)
    altered["foundation"]["requirements"].remove("GAAM-PRIV-003")
    with pytest.raises(ValueError, match="profile mapping differs"):
        module.build(text, prior, altered)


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


def test_primary_document_sections_have_mapped_ids():
    data = module.build(*inputs())
    section = module.SOURCE.read_text().split("### 4.2 Primary Document", 1)[1].split("## 5.", 1)[0]
    lines = [line for line in section.splitlines() if re.search(r"\b(?:MUST|SHOULD)\b", line)]
    assert all(re.search(r"\*\*GAAM-GF-\d+:\*\*", line) for line in lines)
    assert len({row["id"] for row in data["requirements"] if row["id"].startswith("GAAM-GF-")}) == 30


def test_controlled_document_and_invariant_obligations_are_indexed():
    data = module.build(*inputs())
    text = module.SOURCE.read_text()
    for start, end in [("## 12. Controlled documents", "## 13."),
                       ("The following candidate invariants apply", "## 19.")]:
        section = text.split(start, 1)[1].split(end, 1)[0]
        assert all(re.search(r"\*\*GAAM-[A-Z]+-\d+:\*\*", line)
                   for line in section.splitlines() if re.search(r"\b(?:MUST|SHOULD|MAY)\b", line))
    ids = {row["id"] for row in data["requirements"]}
    assert {f"GAAM-INV-{n:03}" for n in range(1, 9)} <= ids
    assert {f"GAAM-CDOC-{n:03}" for n in range(1, 21)} <= ids


def test_remaining_normative_keywords_have_an_id_at_the_statement():
    text = module.SOURCE.read_text().split("## 2. Core metamodel", 1)[1]
    lines = [(n, line) for n, line in enumerate(text.splitlines(), 1)
             if re.search(r"\b(?:MUST|SHALL|SHOULD|MAY)\b", line)]
    assert all(re.match(r"\*\*GAAM-[A-Z]+-\d+:\*\*", line) for _, line in lines)
