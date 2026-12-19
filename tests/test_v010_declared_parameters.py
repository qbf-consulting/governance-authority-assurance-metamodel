"""Candidate parameter declaration cannot launder missing or unsafe thresholds."""
import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
spec = importlib.util.spec_from_file_location("params", BASE / "validate_parameters.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def example():
    return json.loads((BASE / "examples/declared-parameters.json").read_text())


def test_real_candidate_intake_and_no_assurance_claim(tmp_path):
    source = BASE / "examples/declared-parameters.json"
    run = subprocess.run([sys.executable, str(BASE / "validate_parameters.py"), str(source)],
                         capture_output=True, text=True, check=True)
    result = json.loads(run.stdout)
    assert result == {"structurallyConsistent": True,
                      "assessmentState": "author-side-structure-only", "errors": []}
    bad = example()
    bad["effectClasses"][0]["parameters"]["failureMode"] = "continue"
    target = tmp_path / "unsafe.json"
    target.write_text(json.dumps(bad))
    run = subprocess.run([sys.executable, str(BASE / "validate_parameters.py"), str(target)],
                         capture_output=True, text=True)
    assert run.returncode == 1
    assert json.loads(run.stdout)["structurallyConsistent"] is False


def test_missing_and_unsafe_high_impact_parameters_fail():
    base = example()
    assert module.assess(base) == []
    for field, value in (("failureMode", "continue"), ("receiptLevel", "minimal"),
                         ("maxStatusAge", -1), ("maxEvidenceAge", "30")):
        bad = copy.deepcopy(base)
        bad["effectClasses"][0]["parameters"][field] = value
        assert module.assess(bad), field
    bad = copy.deepcopy(base)
    del bad["effectClasses"][0]["parameters"]["failureMode"]
    assert module.assess(bad)


def test_duplicate_class_unknown_requirement_and_unknown_parameter_fail():
    base = example()
    bad = copy.deepcopy(base)
    bad["effectClasses"].append(copy.deepcopy(bad["effectClasses"][0]))
    assert "duplicate effect class" in module.assess(bad)
    bad = copy.deepcopy(base)
    bad["effectClasses"][0]["requirementParameters"] = {
        "GAAM-FAKE-999": {"value": "x", "assessmentRule": "reject"}}
    assert any("unknown candidate requirement" in error for error in module.assess(bad))
    bad = copy.deepcopy(base)
    bad["effectClasses"][0]["parameters"]["unregistered"] = "anything"
    assert module.assess(bad)


def test_declaration_identity_and_ambiguous_json_fail_at_standalone_cli(tmp_path):
    base = example()
    assert len({base["gaamVersion"], base["frameworkVersion"], base["declarationVersion"]}) == 3
    for field in ("gaamVersion", "frameworkVersion", "declarationVersion"):
        bad = copy.deepcopy(base)
        del bad[field]
        assert module.assess(bad)
    for content in (
        (BASE / "examples/declared-parameters.json").read_text().replace(
            '"frameworkVersion": "1.0.0",',
            '"frameworkVersion": "1.0.0", "frameworkVersion": "other",'),
        (BASE / "examples/declared-parameters.json").read_text().replace(
            '"maxStatusAge": 30', '"maxStatusAge": NaN'),
    ):
        path = tmp_path / "ambiguous.json"
        path.write_text(content)
        run = subprocess.run([sys.executable, str(BASE / "validate_parameters.py"), str(path)],
                             capture_output=True, text=True)
        assert run.returncode != 0
        assert "JSON" in run.stderr
