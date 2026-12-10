"""Falsification tests for requirement reference auditing."""
import importlib.util
from pathlib import Path
import pytest

PATH = Path(__file__).resolve().parents[1] / "scripts" / "audit_traceability.py"
spec = importlib.util.spec_from_file_location("audit_traceability", PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def row(name, refs):
    return {"requirement_id": name, "testability": "behavioural-testable", "test_ids": refs}


def test_vector_link_is_not_assurance():
    result = module.audit([row("GAAM-X-001", "v1-valid")], {"v1-valid"})
    item = result["requirements"][0]
    assert item["evidenceDisposition"] == "reference-only"
    assert item["requirementSpecificallyVerified"] is False
    assert result["assuranceLevel"] == "not-assessed"


def test_placeholder_is_never_a_test():
    result = module.audit([row("GAAM-X-002", "claim-level-evidence")], set())
    assert result["requirements"][0]["evidenceDisposition"] == "non-test-placeholder"
    assert not result["requirements"][0]["references"]


def test_missing_reference_is_explicit():
    result = module.audit([row("GAAM-X-003", "nonexistent-rejected")], set())
    assert result["requirements"][0]["unresolved"] == ["nonexistent-rejected"]


def test_duplicate_requirement_fails():
    with pytest.raises(ValueError, match="duplicate"):
        module.audit([row("GAAM-X-004", ""), row("GAAM-X-004", "")], set())


def test_profile_mapping_rejects_placeholder_and_missing_mapping():
    manifests = {"foundation": {"requirements": ["GAAM-X-001"]}}
    rows = [{"requirement_id": "GAAM-X-001", "profiles": "foundation"},
            {"requirement_id": "GAAM-X-002", "profiles": "foundation-or-contextual"}]
    errors = module.profile_mapping_errors(rows, manifests)
    assert len(errors) == 1 and "manifests='none'" in errors[0]
    rows[1]["profiles"] = "none"
    assert not module.profile_mapping_errors(rows, manifests)
    rows[0]["profiles"] = "none"
    assert len(module.profile_mapping_errors(rows, manifests)) == 1
