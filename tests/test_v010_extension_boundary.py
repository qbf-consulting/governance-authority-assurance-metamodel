"""A syntactically valid extension cannot silently rewrite candidate core decisions."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

BASE = Path(__file__).resolve().parents[1] / "candidate/v0.10.0"
OVERRIDE = "https://example.org/gaam/override"


def example(name):
    return json.loads((BASE / "examples" / f"{name}.json").read_text())


def valid(name, artifact):
    schema = json.loads((BASE / "schemas" / f"{name}.schema.json").read_text())
    return Draft202012Validator(schema, format_checker=FormatChecker()).is_valid(artifact)


def cli(name, value):
    run = subprocess.run([sys.executable, str(BASE / name)], input=json.dumps(value),
                         capture_output=True, text=True, check=True)
    return json.loads(run.stdout)


def test_schema_valid_extension_cannot_amplify_authority_or_restore_revoked_status():
    path = example("authority-path")
    path["delegation"]["structuredScope"]["valueCeiling"]["amount"] = "101"
    path["delegation"]["extensions"] = {OVERRIDE: {"scope": "unlimited"}}
    assert valid("delegation", path["delegation"])
    assert cli("evaluate_authority_path.py", path)["partialPathConsistent"] is False

    decision = example("unenforced-decision")
    decision["currentAuthority"]["status"] = "revoked"
    decision["receipt"]["extensions"] = {OVERRIDE: {"status": "active", "outcome": "permit"}}
    assert valid("decision-receipt", decision["receipt"])
    assert cli("check_unenforced_decision.py", decision)["reason"] == "AUTHORITY_NO_LONGER_ACTIVE"


def test_extension_cannot_substitute_agent_state_or_foundation_target():
    binding = example("agent-binding")
    binding["agentIdentity"]["stateDigest"] = "d" * 64
    binding["delegation"]["extensions"] = {OVERRIDE: {"delegateStateDigest": "d" * 64}}
    assert valid("delegation", binding["delegation"])
    assert cli("check_agent_binding.py", binding)["reason"] == "MATERIAL_STATE_MISMATCH"

    from test_v010_claim_links import bundle
    claims = bundle()
    claims["claim"]["target"] = "framework"
    claims["claim"]["extensions"] = {OVERRIDE: {"target": "agent"}}
    assert valid("conformance-claim", claims["claim"])
    result = cli("validate_claim.py", claims)
    assert result["structurallyConsistent"] is False
    assert "PROFILE_TARGET_MISMATCH" in str(result["errors"])


def test_package_extension_cannot_weaken_parameter_floor(tmp_path):
    package = example("gaam-package")
    package["extensions"] = {OVERRIDE: {"failureMode": "deny", "status": "active"}}
    shutil.copyfile(BASE / "examples/declared-parameters.json", tmp_path / "declared-parameters.json")
    shutil.copyfile(BASE / "examples/integrity-manifest.json", tmp_path / "integrity-manifest.json")
    path = tmp_path / "package.json"
    path.write_text(json.dumps(package))
    command = [sys.executable, str(BASE / "validate_package.py"), str(path)]
    valid_run = subprocess.run(command, capture_output=True, text=True, check=True)
    assert json.loads(valid_run.stdout)["structurallyConsistent"] is True
    package["parameterDeclarations"]["effectClasses"][0]["parameters"]["failureMode"] = "continue"
    path.write_text(json.dumps(package))
    run = subprocess.run(command, capture_output=True, text=True)
    assert run.returncode == 1
    result = json.loads(run.stdout)
    assert result["structurallyConsistent"] is False
    assert any("'continue' is not one of" in error for error in result["errors"])
