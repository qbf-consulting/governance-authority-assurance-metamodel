"""Candidate package intake binds declarations without claiming authority or integrity proof."""
import copy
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
        lambda p: p["parameterDeclarations"]["effectClasses"][0]["parameters"].update(failureMode="continue"),
        lambda p: p.update(artifacts=[]),
    ):
        bad = copy.deepcopy(base)
        mutate(bad)
        assert module.check(bad, BASE / "examples")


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


def test_structural_success_does_not_prove_integrity_or_threshold_legitimacy():
    bad = example()
    bad["integrity"]["manifest"] = "unverified-value"
    assert module.check(bad, BASE / "examples") == []
