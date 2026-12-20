"""Versioned profile closure must reject missing and mislabelled obligations."""
import importlib.util
import copy
import json
import pytest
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


def test_same_version_manifest_cannot_silently_permit_exclusions():
    source, manifests, pages = inputs()
    manifests["agentic-systems"]["permittedExclusions"] = ["GAAM-AGT-023"]
    assert any("permits no exclusions" in e for e in module.check_profiles(source, manifests, pages))
    schema = json.loads((module.SCHEMA_BASE / "profile-manifest.schema.json").read_text())
    from jsonschema import Draft202012Validator
    assert not Draft202012Validator(schema).is_valid(manifests["agentic-systems"])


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


def test_versioned_schema_family_ids_and_extension_boundary_cannot_drift():
    candidate = {p.name.removesuffix(".schema.json"): json.loads(p.read_text())
                 for p in module.SCHEMA_BASE.glob("*.schema.json")}
    frozen = {p.name.removesuffix(".schema.json") for p in (ROOT / "schemas").glob("*.schema.json")}
    assert module.check_schema_set(candidate, frozen) == []
    changed = copy.deepcopy(candidate)
    changed.pop("authority")
    assert any("schema family mismatch" in e for e in module.check_schema_set(changed, frozen))
    changed = copy.deepcopy(candidate)
    changed["delegation"]["$id"] = "https://example.org/old/delegation.schema.json"
    assert any("$id mismatch" in e for e in module.check_schema_set(changed, frozen))
    changed = copy.deepcopy(candidate)
    changed["authority"]["properties"]["extensions"]["propertyNames"]["pattern"] = "^https?://[^ ]+$"
    assert any("extension key contract mismatch" in e for e in module.check_schema_set(changed, frozen))


def test_decision_outcomes_match_candidate_text_schema_and_vocabulary():
    source = inputs()[0]
    receipt = json.loads((module.SCHEMA_BASE / "decision-receipt.schema.json").read_text())
    vocabulary = json.loads(module.OUTCOMES.read_text())
    assert module.check_outcomes(source, receipt, vocabulary) == []
    changed = copy.deepcopy(vocabulary)
    changed["values"].remove("terminate")
    assert "candidate decision outcome text/vocabulary mismatch" in module.check_outcomes(source, receipt, changed)
    changed = copy.deepcopy(receipt)
    changed["properties"]["outcome"]["enum"].remove("route-for-review")
    assert "candidate receipt outcome/vocabulary mismatch" in module.check_outcomes(source, changed, vocabulary)
    changed = source.replace("and terminate.", "and allow.")
    assert "candidate decision outcome text/vocabulary mismatch" in module.check_outcomes(changed, receipt, vocabulary)
    changed = copy.deepcopy(vocabulary)
    changed["version"] = "0.9.0"
    assert any("identity" in e for e in module.check_outcomes(source, receipt, changed))


def test_generic_lifecycle_parity_rejects_schema_and_vocabulary_drift():
    schemas = {p.name.removesuffix(".schema.json"): json.loads(p.read_text())
               for p in module.SCHEMA_BASE.glob("*.schema.json")}
    candidate = json.loads(module.LIFECYCLE.read_text())
    frozen = json.loads((ROOT / "vocabularies/lifecycle-states.json").read_text())
    assert module.check_lifecycle(schemas, candidate, frozen) == []
    altered = copy.deepcopy(schemas)
    altered["delegation"]["properties"]["status"]["enum"].remove("revoked")
    assert any("delegation" in e for e in module.check_lifecycle(altered, candidate, frozen))
    altered = copy.deepcopy(schemas)
    branch = next(b for b in altered["governance-event"]["allOf"]
                  if b.get("if", {}).get("properties", {}).get("artifactKind", {}).get("const") == "generic")
    branch["then"]["properties"]["newState"]["enum"].append("self-authorized")
    assert any("governance-event" in e for e in module.check_lifecycle(altered, candidate, frozen))
    changed = copy.deepcopy(candidate)
    changed["values"].append("active")
    assert any("uniqueness" in e for e in module.check_lifecycle(schemas, changed, frozen))


def test_event_and_redress_domains_reject_candidate_drift():
    schemas = {p.name.removesuffix(".schema.json"): json.loads(p.read_text())
               for p in module.SCHEMA_BASE.glob("*.schema.json")}
    vocabularies = {name: json.loads((module.VOCABULARIES / f"{name}.json").read_text())
                    for name in ("governance-event-types", "appeal-states", "remedy-states")}
    assert module.check_event_domains(schemas, vocabularies) == []
    changed = copy.deepcopy(schemas)
    changed["governance-event"]["properties"]["eventType"]["enum"].remove("revoked")
    assert any("event type" in e for e in module.check_event_domains(changed, vocabularies))
    changed = copy.deepcopy(schemas)
    changed["remedy"]["properties"]["status"]["enum"].append("active")
    assert any("remedy: status" in e for e in module.check_event_domains(changed, vocabularies))
    changed = copy.deepcopy(schemas)
    branch = next(b for b in changed["governance-event"]["allOf"]
                  if b.get("if", {}).get("properties", {}).get("artifactKind", {}).get("const") == "appeal")
    branch["then"]["properties"]["newState"]["enum"].append("active")
    assert any("appeal state" in e for e in module.check_event_domains(changed, vocabularies))
    changed_vocab = copy.deepcopy(vocabularies)
    changed_vocab["governance-event-types"]["version"] = "0.9.0"
    assert any("identity" in e for e in module.check_event_domains(schemas, changed_vocab))


def test_candidate_validator_entrypoint_rejects_event_vocabulary_drift(tmp_path, monkeypatch, capsys):
    for name in ("governance-event-types", "appeal-states", "remedy-states"):
        data = json.loads((module.VOCABULARIES / f"{name}.json").read_text())
        if name == "governance-event-types":
            data["values"].remove("revoked")
        (tmp_path / f"{name}.json").write_text(json.dumps(data))
    monkeypatch.setattr(module, "VOCABULARIES", tmp_path)
    with pytest.raises(SystemExit) as exc:
        module.main()
    assert exc.value.code == 1
    assert "event type/vocabulary mismatch" in capsys.readouterr().out


def test_delegation_end_text_and_schema_cannot_diverge():
    source = inputs()[0]
    schema = json.loads((module.SCHEMA_BASE / "delegation.schema.json").read_text())
    assert module.check_delegation_end(source, schema) == []
    changed = source.replace("an explicit effective end or one or more termination conditions",
                             "an explicit effective end and termination conditions")
    assert module.check_delegation_end(changed, schema)
    changed_schema = copy.deepcopy(schema)
    changed_schema["anyOf"].pop()
    assert module.check_delegation_end(source, changed_schema)
    changed_schema = copy.deepcopy(schema)
    changed_schema["properties"]["terminationConditions"]["minItems"] = 0
    assert module.check_delegation_end(source, changed_schema)
