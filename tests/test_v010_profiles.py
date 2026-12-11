"""Versioned profile closure must reject missing and mislabelled obligations."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("validate_v010_profiles", ROOT / "scripts" / "validate_v010_profiles.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def inputs():
    base = ROOT / "candidate" / "v0.10.0" / "profiles"
    manifests = {p.stem: json.loads(p.read_text()) for p in (base / "manifests").glob("*.json")}
    pages = {p.name.removesuffix("-profile.md"): p.read_text() for p in base.glob("*-profile.md")}
    source = (ROOT / "candidate" / "v0.10.0" / "specification.md").read_text()
    return source, manifests, pages


def test_current_candidate_covers_all_frozen_requirements():
    assert module.check_profiles(*inputs()) == []


def test_missing_framework_requirement_is_detected():
    source, manifests, pages = inputs()
    manifests["foundation"]["requirements"].remove("GAAM-GF-001")
    errors = module.check_profiles(source, manifests, pages)
    assert any("GAAM-GF-001" in e for e in errors)


def test_profile_home_cannot_be_replaced_by_an_unrelated_profile():
    source, manifests, pages = inputs()
    manifests["trust-graph"]["requirements"].remove("GAAM-GRAPH-002")
    manifests["foundation"]["requirements"].append("GAAM-GRAPH-002")
    errors = module.check_profiles(source, manifests, pages)
    assert any("trust-graph: missing home requirements" in e for e in errors)


def test_older_dependency_and_unknown_requirement_cannot_pass():
    source, manifests, pages = inputs()
    manifests["agentic-systems"]["dependencies"] = ["gaam:profile:foundation:0.9.0"]
    manifests["agentic-systems"]["requirements"].append("GAAM-AGT-999")
    errors = module.check_profiles(source, manifests, pages)
    assert any("missing dependency" in e for e in errors)
    assert any("GAAM-AGT-999" in e for e in errors)


def test_new_agent_and_time_obligations_are_mapped():
    source, manifests, pages = inputs()
    assert module.check_profiles(source, manifests, pages) == []
    manifests["agentic-systems"]["requirements"].remove("GAAM-AGT-023")
    manifests["foundation"]["requirements"].remove("GAAM-TIME-003")
    errors = module.check_profiles(source, manifests, pages)
    assert any("GAAM-AGT-023" in e for e in errors)
    assert any("GAAM-TIME-003" in e for e in errors)


def test_frozen_id_cannot_be_dropped_from_draft():
    source, manifests, pages = inputs()
    frozen = module.FROZEN.read_text()
    source = source.replace("**GAAM-EFF-001:**", "**GAAM-EFF-REMOVED:**")
    errors = module.check_profiles(source, manifests, pages, frozen)
    assert any("candidate removed frozen requirement IDs" in e for e in errors)


def test_claimable_targets_match_manifests_and_spec_table():
    source, manifests, pages = inputs()
    targets = json.loads(module.TARGETS.read_text())
    assert module.check_profiles(source, manifests, pages, targets=targets) == []
    manifests["foundation"]["conformanceTargets"] = ["unregistered-framework"]
    errors = module.check_profiles(source, manifests, pages, targets=targets)
    assert any("target vocabulary/profile mismatch" in e for e in errors)
    source = source.replace("| `decision-receipt` |", "| `missing-receipt` |")
    errors = module.check_profiles(source, inputs()[1], pages, targets=targets)
    assert "§15.1 target table/vocabulary mismatch" in errors
