"""Candidate package intake binds declarations without claiming authority or integrity proof."""
import copy
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
spec = importlib.util.spec_from_file_location("candidate_package", BASE / "validate_package.py")
module = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(BASE))
spec.loader.exec_module(module)


def example():
    return json.loads((BASE / "examples/gaam-package.json").read_text())


def test_cli_accepts_candidate_example_with_narrow_result():
    run = subprocess.run([sys.executable, str(BASE / "validate_package.py"),
                          str(BASE / "examples/gaam-package.json")],
                         capture_output=True, text=True, check=True)
    assert json.loads(run.stdout) == {"structurallyConsistent": True,
                                      "assessmentState": "author-side-structure-only", "errors": []}
    old = json.loads((ROOT / "schemas/gaam-package.schema.json").read_text())
    assert not Draft202012Validator(old).is_valid(example())


def test_missing_or_mismatched_declaration_and_unsafe_floor_fail():
    base = example()
    for mutate in (
        lambda p: p.pop("parameterDeclarations"),
        lambda p: p["parameterDeclarations"].update(frameworkId="urn:other"),
        lambda p: p["parameterDeclarations"].update(frameworkVersion="other"),
        lambda p: p["parameterDeclarations"]["effectClasses"][0]["parameters"].update(failureMode="continue"),
        lambda p: p.update(artifacts=[]),
    ):
        bad = copy.deepcopy(base)
        mutate(bad)
        assert module.check(bad, BASE / "examples")


def test_cli_rejects_embedded_policy_override_of_digest_checked_artifact(tmp_path):
    base = example()
    (tmp_path / "declared-parameters.json").write_bytes(
        (BASE / "examples/declared-parameters.json").read_bytes())
    assert module.check(base, tmp_path) == []
    bad = copy.deepcopy(base)
    bad["parameterDeclarations"]["effectClasses"][0]["parameters"]["maxStatusAge"] = 31
    path = tmp_path / "package.json"
    path.write_text(json.dumps(bad))
    run = subprocess.run([sys.executable, str(BASE / "validate_package.py"), str(path)],
                         capture_output=True, text=True)
    assert run.returncode == 1
    result = json.loads(run.stdout)
    assert result["structurallyConsistent"] is False
    assert any("no matching digest-verified JSON artifact" in e for e in result["errors"])
    assert module.check(bad) == []  # The schema and embedded declaration alone accept it.


def test_cli_rejects_requirement_parameter_alias_for_named_effect_class_parameter(tmp_path):
    base = example()
    declaration = base["parameterDeclarations"]
    assert declaration["effectClasses"][0]["parameters"]["maxStatusAge"] == 30
    for requirement, value in (("GAAM-RUN-011", 999999), ("GAAM-RUN-011", 30),
                               ("GAAM-TIME-004", 999999)):
        bad = copy.deepcopy(base)
        bad_declaration = bad["parameterDeclarations"]
        bad_declaration["effectClasses"][0]["requirementParameters"][requirement] = {
            "value": value, "assessmentRule": "Use this value for status checks."}
        content = json.dumps(bad_declaration).encode()
        (tmp_path / "declared-parameters.json").write_bytes(content)
        bad["artifacts"][0]["sha256"] = hashlib.sha256(content).hexdigest()
        path = tmp_path / "package.json"
        path.write_text(json.dumps(bad))
        run = subprocess.run([sys.executable, str(BASE / "validate_package.py"), str(path)],
                             capture_output=True, text=True)
        assert run.returncode == 1
        result = json.loads(run.stdout)
        assert result["structurallyConsistent"] is False
        assert result["assessmentState"] == "author-side-structure-only"
        assert module.check(bad, tmp_path)
    assert not module.check(base, BASE / "examples")  # Unmapped EVID-002 still supplements.


def test_package_structure_cannot_establish_consequential_effect_floor(tmp_path):
    package = example()
    declaration = package["parameterDeclarations"]
    declaration["effectClasses"][0]["id"] = "payment-as-message"
    declaration["effectClasses"][0]["impact"] = "ordinary"
    content = json.dumps(declaration).encode()
    (tmp_path / "declared-parameters.json").write_bytes(content)
    package["artifacts"][0]["sha256"] = hashlib.sha256(content).hexdigest()
    path = tmp_path / "package.json"
    path.write_text(json.dumps(package))
    run = subprocess.run([sys.executable, str(BASE / "validate_package.py"), str(path)],
                         capture_output=True, text=True, check=True)
    assert json.loads(run.stdout) == {"structurallyConsistent": True,
                                      "assessmentState": "author-side-structure-only", "errors": []}
    # The package has no authoritative effect inventory: a renamed value transfer
    # cannot be classified from this label, nor inferred to meet GAAM-EFF-003.


def test_digest_checked_json_cannot_alias_boolean_to_integer_or_hide_duplicate_keys(tmp_path):
    base = example()
    declaration = copy.deepcopy(base["parameterDeclarations"])
    declaration["effectClasses"][0]["parameters"]["maxDelegationDepth"] = True
    for content in (
        json.dumps(declaration).encode(),
        (json.dumps(base["parameterDeclarations"])[:-1] + ',"frameworkId":"urn:other"}').encode(),
    ):
        (tmp_path / "declared-parameters.json").write_bytes(content)
        bad = copy.deepcopy(base)
        bad["artifacts"][0]["sha256"] = hashlib.sha256(content).hexdigest()
        path = tmp_path / "package.json"
        path.write_text(json.dumps(bad))
        run = subprocess.run([sys.executable, str(BASE / "validate_package.py"), str(path)],
                             capture_output=True, text=True)
        assert run.returncode == 1
        assert any("no matching digest-verified JSON artifact" in e
                   for e in json.loads(run.stdout)["errors"])
    assert module.check(base, BASE / "examples") == []


def test_package_cli_rejects_duplicate_policy_key(tmp_path):
    raw = (BASE / "examples/gaam-package.json").read_text()
    path = tmp_path / "package.json"
    path.write_text(raw.replace('"packageVersion": "0.1.0",',
                                '"packageVersion": "0.1.0", "packageVersion": "other",'))
    run = subprocess.run([sys.executable, str(BASE / "validate_package.py"), str(path)],
                         capture_output=True, text=True)
    assert run.returncode != 0
    assert "duplicate JSON key: packageVersion" in run.stderr


def test_package_framework_and_gaam_versions_are_separate_at_cli(tmp_path):
    base = example()
    (tmp_path / "declared-parameters.json").write_bytes(
        (BASE / "examples/declared-parameters.json").read_bytes())
    assert len({base["gaamVersion"], base["packageVersion"], base["frameworkVersion"]}) == 3
    assert module.check(base, tmp_path) == []
    for field in ("gaamVersion", "packageVersion", "frameworkVersion"):
        for value in (None, ""):
            bad = copy.deepcopy(base)
            if value is None:
                bad.pop(field)
            else:
                bad[field] = value
            path = tmp_path / "package.json"
            path.write_text(json.dumps(bad))
            run = subprocess.run([sys.executable, str(BASE / "validate_package.py"), str(path)],
                                 capture_output=True, text=True)
            assert run.returncode == 1, (field, value)
            assert json.loads(run.stdout)["structurallyConsistent"] is False
    forged = copy.deepcopy(base)
    forged["frameworkVersion"] = "unverified-claim"
    assert "parameter declaration framework version mismatch" in module.check(forged, tmp_path)
    forged["parameterDeclarations"]["frameworkVersion"] = "unverified-claim"
    content = json.dumps(forged["parameterDeclarations"]).encode()
    (tmp_path / "declared-parameters.json").write_bytes(content)
    forged["artifacts"][0]["sha256"] = hashlib.sha256(content).hexdigest()
    assert module.check(forged, tmp_path) == []  # Matching strings do not authenticate the framework.


def test_artifact_escape_missing_file_and_symlink_are_rejected(tmp_path):
    base = example()
    (tmp_path / "declared-parameters.json").write_bytes((BASE / "examples/declared-parameters.json").read_bytes())
    assert module.check(base, tmp_path) == []
    (tmp_path / "declared-parameters.json").write_text("tampered")
    assert any("digest mismatch" in error for error in module.check(base, tmp_path))
    (tmp_path / "declared-parameters.json").write_bytes((BASE / "examples/declared-parameters.json").read_bytes())
    for path in ("../secret.json", "missing.json", "/tmp/secret.json"):
        bad = copy.deepcopy(base)
        bad["artifacts"][0]["path"] = path
        assert module.check(bad, tmp_path)
    (tmp_path / "linked.json").symlink_to(BASE / "examples/declared-parameters.json")
    bad = copy.deepcopy(base)
    bad["artifacts"][0]["path"] = "linked.json"
    assert module.check(bad, tmp_path)


def test_cli_rejects_duplicate_artifact_identity_and_path(tmp_path):
    base = example()
    (tmp_path / "declared-parameters.json").write_bytes(
        (BASE / "examples/declared-parameters.json").read_bytes())
    for duplicate_key in ("id", "path"):
        bad = copy.deepcopy(base)
        duplicate = copy.deepcopy(bad["artifacts"][0])
        if duplicate_key == "id":
            duplicate["path"] = "other.json"
        else:
            duplicate["id"] = "urn:example:artifact:other"
        (tmp_path / "other.json").write_bytes((tmp_path / "declared-parameters.json").read_bytes())
        bad["artifacts"].append(duplicate)
        path = tmp_path / "package.json"
        path.write_text(json.dumps(bad))
        run = subprocess.run([sys.executable, str(BASE / "validate_package.py"), str(path)],
                             capture_output=True, text=True)
        assert run.returncode == 1
        assert json.loads(run.stdout)["errors"] == [f"duplicate artifact {duplicate_key}"]
    valid = copy.deepcopy(base)
    valid["artifacts"].append({**valid["artifacts"][0], "id": "urn:example:artifact:other", "path": "other.json"})
    assert module.check(valid, tmp_path) == []


def test_structural_success_does_not_prove_integrity_or_threshold_legitimacy():
    bad = example()
    bad["integrity"]["manifest"] = "unverified-value"
    assert module.check(bad, BASE / "examples") == []


def test_package_effective_period_is_required_and_nonempty_at_the_cli(tmp_path):
    base = example()
    (tmp_path / "declared-parameters.json").write_bytes(
        (BASE / "examples/declared-parameters.json").read_bytes())
    for change in (
        lambda p: p.pop("effectiveFrom"),
        lambda p: p.pop("effectiveUntil"),
        lambda p: p.update(effectiveFrom="yesterday-ish"),
        lambda p: p.update(effectiveUntil="2027-01-01T00:00:00"),
        lambda p: p.update(effectiveUntil="2026-12-01T00:00:00Z"),
        lambda p: p.update(effectiveUntil="2026-11-30T23:59:59Z"),
        lambda p: p.update(effectiveUntil="2026-12-01T05:30:00+05:30"),
    ):
        bad = copy.deepcopy(base)
        change(bad)
        path = tmp_path / "package.json"
        path.write_text(json.dumps(bad))
        run = subprocess.run([sys.executable, str(BASE / "validate_package.py"), str(path)],
                             capture_output=True, text=True)
        assert run.returncode == 1
        assert json.loads(run.stdout)["structurallyConsistent"] is False
    valid = copy.deepcopy(base)
    valid["effectiveFrom"] = "2026-12-01T05:30:00+05:30"
    assert module.check(valid, tmp_path) == []


def test_historical_package_without_period_retains_its_original_schema():
    schema = json.loads((ROOT / "schemas/gaam-package.schema.json").read_text())
    historical = {key: example()[key] for key in schema["required"]}
    historical["gaamVersion"] = "0.9.0"
    historical["profiles"] = ["gaam:profile:foundation:0.9.0"]
    historical["artifacts"][0].pop("sha256")
    assert Draft202012Validator(schema).is_valid(historical)
    assert module.check(historical)


def test_structural_period_check_does_not_claim_current_applicability():
    expired = example()
    expired["effectiveUntil"] = "2026-12-02T00:00:00Z"
    assert module.check(expired, BASE / "examples") == []
    # The CLI has no trusted evaluation time or authenticated current package state.
    # A passing interval comparison cannot establish an operative package.
