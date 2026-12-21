"""A complete gap route cannot masquerade as verified requirements."""
import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
spec = importlib.util.spec_from_file_location("triage", ROOT / "scripts/generate_v010_evidence_triage.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def catalogue():
    return json.loads((BASE / "requirement-traceability.json").read_text())


def test_generated_triage_exactly_covers_unreferenced_testable_ids():
    data = module.build(catalogue())
    assert data == json.loads((BASE / "evidence-triage.json").read_text())
    assert len(data["gaps"]) == data["counts"]["total"] == 129
    assert data["counts"]["firstReviewWave"] == 20
    assert data["counts"]["materialityUnassessed"] == 109
    assert set(data["counts"]["byRoute"].values()) == {54, 32, 43}
    assert {x["id"] for x in data["gaps"]} == {
        x["id"] for x in catalogue()["requirements"] if x["gapIssue"] == 135}
    assert all(x["disposition"] == "unresolved" and x["requirementSpecificallyVerified"] is False
               for x in data["gaps"])
    assert subprocess.run([sys.executable, str(module.__file__), "--check"],
                          capture_output=True, text=True).returncode == 0


def test_new_reference_or_missing_gap_requires_fresh_disposition():
    changed = copy.deepcopy(catalogue())
    row = next(x for x in changed["requirements"] if x["id"] == "GAAM-RUN-010")
    row["associatedTestReferences"] = ["test-that-needs-review"]
    with pytest.raises(ValueError, match="acquired evidence"):
        module.build(changed)
    changed = copy.deepcopy(catalogue())
    row = next(x for x in changed["requirements"] if x["id"] == "GAAM-RUN-010")
    row["gapIssue"] = None
    changed["testableWithoutExecutableReference"] -= 1
    with pytest.raises(ValueError, match="non-gap IDs"):
        module.build(changed)
    changed = copy.deepcopy(catalogue())
    changed["requirements"].append(copy.deepcopy(changed["requirements"][0]))
    with pytest.raises(ValueError, match="duplicate requirement ID"):
        module.build(changed)
