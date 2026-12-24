"""Candidate package intake binds declarations without claiming authority or integrity proof."""
import copy
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from test_v010_claim_links import bundle as claim_bundle, requirements, AT

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
spec = importlib.util.spec_from_file_location("candidate_package", BASE / "validate_package.py")
module = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(BASE))
spec.loader.exec_module(module)


def example():
    return json.loads((BASE / "examples/gaam-package.json").read_text())


def write_manifest(package, directory):
    manifest_id = package['integrity']['manifest']
    manifest = {'packageId': package['id'], 'frameworkId': package['frameworkId'],
                'frameworkVersion': package['frameworkVersion'],
                'artifacts': [{'id': a['id'], 'sha256': a['sha256']} for a in package['artifacts']
                              if a['id'] != manifest_id]}
    content = (json.dumps(manifest, indent=2) + '\n').encode()
    (directory / 'integrity-manifest.json').write_bytes(content)
    next(a for a in package['artifacts'] if a['id'] == manifest_id)['sha256'] = hashlib.sha256(content).hexdigest()


def test_cli_accepts_candidate_example_with_narrow_result():
    run = subprocess.run([sys.executable, str(BASE / "validate_package.py"),
                          str(BASE / "examples/gaam-package.json")],
                         capture_output=True, text=True, check=True)
    assert json.loads(run.stdout) == {"structurallyConsistent": True,
                                      "assessmentState": "author-side-structure-only", "errors": []}
    old = json.loads((ROOT / "schemas/gaam-package.schema.json").read_text())
    assert not Draft202012Validator(old).is_valid(example())


def test_package_resolves_cross_target_foundation_claim_without_treating_token_as_evidence(tmp_path):
    package = example()
    data = claim_bundle()
    profile = data['claim']['profiles'][0]
    data['claim']['governingFramework'] = package['frameworkId']
    data['dependencies']['framework-claim1']['subjectId'] = package['frameworkId']
    package['profiles'] = [profile]
    package['schemas'].append('conformance-claim.schema.json')
    package['profileClaims'] = [{'profile': profile, 'claimArtifactId': 'agent-claim-bundle'}]
    content = json.dumps({'claim': data['claim'], 'dependencies': data['dependencies']}).encode()
    package['artifacts'].append({'id': 'agent-claim-bundle', 'path': 'claim-bundle.json',
                                 'mediaType': 'application/json', 'sha256': hashlib.sha256(content).hexdigest()})
    (tmp_path / 'declared-parameters.json').write_bytes((BASE / 'examples/declared-parameters.json').read_bytes())
    (tmp_path / 'claim-bundle.json').write_bytes(content)
    path = tmp_path / 'package.json'
    write_manifest(package, tmp_path)

    def intake(value, at=AT):
        # Keep the manifest bound when this scenario changes the artifact inventory.
        write_manifest(value, tmp_path)
        path.write_text(json.dumps(value))
        cmd = [sys.executable, str(BASE / 'validate_package.py'), str(path)]
        if at is not None:
            cmd += ['--at', at]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode, json.loads(result.stdout)

    assert intake(package) == (0, {'structurallyConsistent': True,
                                   'assessmentState': 'author-side-structure-only', 'errors': []})
    invalid_shape = copy.deepcopy(package)
    invalid_shape['profiles'] = [{'id': profile}]
    assert intake(invalid_shape)[0] == 1  # Malformed input gets a verdict, not a CLI crash.
    invalid_shape = copy.deepcopy(package)
    invalid_shape['profileClaims'][0]['claimArtifactId'] = ['agent-claim-bundle']
    assert intake(invalid_shape)[0] == 1
    assert 'profile claim assessment time required' in intake(package, None)[1]['errors']
    missing = copy.deepcopy(package)
    missing.pop('profileClaims')
    schema = json.loads((BASE / 'schemas/gaam-package.schema.json').read_text())
    parameter_schema = json.loads((BASE / 'schemas/declared-parameters.schema.json').read_text())
    registry = Registry().with_resource(parameter_schema['$id'], Resource.from_contents(parameter_schema))
    validator = Draft202012Validator(schema, registry=registry)
    assert validator.is_valid(example())
    assert not validator.is_valid(missing)
    assert 'profile claim set does not match non-Foundation profiles' in intake(missing)[1]['errors']
    substituted = copy.deepcopy(package)
    substituted['profileClaims'][0]['claimArtifactId'] = package['artifacts'][0]['id']
    assert 'profile claim bundle invalid' in intake(substituted)[1]['errors']
    duplicate = copy.deepcopy(package)
    duplicate['profileClaims'].append(copy.deepcopy(duplicate['profileClaims'][0]))
    assert 'profile claim set does not match non-Foundation profiles' in intake(duplicate)[1]['errors']
    tampered = copy.deepcopy(package)
    tampered['artifacts'][-1]['sha256'] = '0' * 64
    assert 'profile claim artifact is missing or not digest-verified JSON' in intake(tampered)[1]['errors']
    stale = copy.deepcopy(package)
    assert 'CLAIM_OUTSIDE_VALIDITY' in intake(stale, '2027-01-01T00:00:00Z')[1]['errors']
    assert 'package outside declared effective period' in intake(stale, '2027-01-01T00:00:00Z')[1]['errors']
    bounded = copy.deepcopy(package)
    bounded['effectiveUntil'] = '2026-12-11T13:00:00Z'
    assert intake(bounded, '2026-12-11T13:00:00Z')[1]['errors'] == [
        'package outside declared effective period']  # Claim remains valid at this instant.
    unrelated = copy.deepcopy(data)
    unrelated['dependencies']['framework-claim1']['subjectId'] = 'urn:other:framework'
    forged_content = json.dumps({'claim': unrelated['claim'], 'dependencies': unrelated['dependencies']}).encode()
    (tmp_path / 'claim-bundle.json').write_bytes(forged_content)
    unrelated_package = copy.deepcopy(package)
    unrelated_package['artifacts'][-1]['sha256'] = hashlib.sha256(forged_content).hexdigest()
    assert 'UNRELATED_FRAMEWORK' in intake(unrelated_package)[1]['errors']
    forged_issuer = copy.deepcopy(data)
    forged_issuer['dependencies']['framework-claim1']['issuedBy'] = 'unverified-issuer'
    forged_content = json.dumps({'claim': forged_issuer['claim'], 'dependencies': forged_issuer['dependencies']}).encode()
    (tmp_path / 'claim-bundle.json').write_bytes(forged_content)
    limited = copy.deepcopy(package)
    limited['artifacts'][-1]['sha256'] = hashlib.sha256(forged_content).hexdigest()
    assert intake(limited)[1]['structurallyConsistent'] is True  # No source authentication.

    runtime = 'gaam:profile:runtime-governance:0.10.0'
    machine = 'gaam:profile:machine-actionable-governance:0.10.0'
    composite = copy.deepcopy(data)
    composite['claim']['profiles'] = [runtime, machine]
    composite['claim']['target'] = 'policy-engine'
    composite['claim']['applicableRequirements'] = sorted(
        set(requirements('runtime-governance')) | set(requirements('machine-actionable-governance')))
    content = json.dumps({'claim': composite['claim'], 'dependencies': composite['dependencies']}).encode()
    (tmp_path / 'claim-bundle.json').write_bytes(content)
    unlisted = copy.deepcopy(package)
    unlisted['profiles'] = [runtime]
    unlisted['profileClaims'] = [{'profile': runtime, 'claimArtifactId': 'agent-claim-bundle'}]
    unlisted['artifacts'][-1]['sha256'] = hashlib.sha256(content).hexdigest()
    assert intake(unlisted)[1]['errors'] == ['profile claim contains unlisted profile']
    complete = copy.deepcopy(unlisted)
    complete['profiles'].append(machine)
    complete['profileClaims'].append({'profile': machine, 'claimArtifactId': 'agent-claim-bundle'})
    assert intake(complete)[1]['structurallyConsistent'] is True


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
    write_manifest(base, tmp_path)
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
    write_manifest(package, tmp_path)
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
    write_manifest(base, tmp_path)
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
    write_manifest(forged, tmp_path)
    assert module.check(forged, tmp_path) == []  # Matching strings do not authenticate the framework.


def test_artifact_escape_missing_file_and_symlink_are_rejected(tmp_path):
    base = example()
    (tmp_path / "declared-parameters.json").write_bytes((BASE / "examples/declared-parameters.json").read_bytes())
    write_manifest(base, tmp_path)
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
    write_manifest(base, tmp_path)
    for duplicate_key in ("id", "path"):
        bad = copy.deepcopy(base)
        duplicate = copy.deepcopy(bad["artifacts"][0])
        if duplicate_key == "id":
            duplicate["path"] = "other.json"
        else:
            duplicate["id"] = "urn:example:artifact:other"
        (tmp_path / "other.json").write_bytes((tmp_path / "declared-parameters.json").read_bytes())
        bad["artifacts"].append(duplicate)
        write_manifest(bad, tmp_path)
        path = tmp_path / "package.json"
        path.write_text(json.dumps(bad))
        run = subprocess.run([sys.executable, str(BASE / "validate_package.py"), str(path)],
                             capture_output=True, text=True)
        assert run.returncode == 1
        assert f"duplicate artifact {duplicate_key}" in json.loads(run.stdout)["errors"]
    valid = copy.deepcopy(base)
    valid["artifacts"].append({**valid["artifacts"][0], "id": "urn:example:artifact:other", "path": "other.json"})
    write_manifest(valid, tmp_path)
    assert module.check(valid, tmp_path) == []


def test_structural_success_does_not_prove_integrity_or_threshold_legitimacy():
    bad = example()
    bad["integrity"]["manifest"] = "unverified-value"
    assert "integrity manifest is missing or not digest-verified JSON" in module.check(bad, BASE / "examples")
    forged = example()
    forged['frameworkVersion'] = 'unverified-revision'
    forged['parameterDeclarations']['frameworkVersion'] = 'unverified-revision'
    assert module.check(forged, BASE / 'examples')  # Matching strings still need a matching manifest.


def test_integrity_manifest_requires_exact_digest_checked_artifact_inventory(tmp_path):
    package = example()
    (tmp_path / 'declared-parameters.json').write_bytes((BASE / 'examples/declared-parameters.json').read_bytes())
    write_manifest(package, tmp_path)
    assert module.check(package, tmp_path) == []
    (tmp_path / 'integrity-manifest.json').unlink()
    assert 'integrity manifest is missing or not digest-verified JSON' in module.check(package, tmp_path)
    write_manifest(package, tmp_path)
    manifest = json.loads((tmp_path / 'integrity-manifest.json').read_text())
    manifest['artifacts'][0]['sha256'] = '0' * 64
    content = json.dumps(manifest).encode()
    (tmp_path / 'integrity-manifest.json').write_bytes(content)
    package['artifacts'][1]['sha256'] = hashlib.sha256(content).hexdigest()
    assert 'integrity manifest does not match package artifacts and framework' in module.check(package, tmp_path)
    manifest['artifacts'] = []
    content = json.dumps(manifest).encode()
    (tmp_path / 'integrity-manifest.json').write_bytes(content)
    package['artifacts'][1]['sha256'] = hashlib.sha256(content).hexdigest()
    assert 'integrity manifest does not match package artifacts and framework' in module.check(package, tmp_path)
    manifest['artifacts'] = [{'id': package['artifacts'][0]['id'], 'sha256': package['artifacts'][0]['sha256']}] * 2
    content = json.dumps(manifest).encode()
    (tmp_path / 'integrity-manifest.json').write_bytes(content)
    package['artifacts'][1]['sha256'] = hashlib.sha256(content).hexdigest()
    assert 'integrity manifest does not match package artifacts and framework' in module.check(package, tmp_path)
    # An internally consistent republisher can still choose arbitrary governing values.
    forged = example()
    forged['frameworkVersion'] = 'unverified-revision'
    forged['parameterDeclarations']['frameworkVersion'] = 'unverified-revision'
    declaration = json.dumps(forged['parameterDeclarations']).encode()
    (tmp_path / 'declared-parameters.json').write_bytes(declaration)
    forged['artifacts'][0]['sha256'] = hashlib.sha256(declaration).hexdigest()
    write_manifest(forged, tmp_path)
    assert module.check(forged, tmp_path) == []  # Local identity, not publication authority.


def test_package_cli_rejects_digest_verified_but_schema_invalid_known_artifact(tmp_path):
    package = example()
    (tmp_path / 'declared-parameters.json').write_bytes((BASE / 'examples/declared-parameters.json').read_bytes())
    artifact = tmp_path / 'authority.json'
    package['artifacts'].append({'id': 'urn:example:artifact:authority', 'path': artifact.name,
                                 'mediaType': 'application/json', 'sha256': '0' * 64})
    path = tmp_path / 'package.json'

    def intake(payload):
        content = json.dumps(payload).encode() if not isinstance(payload, bytes) else payload
        artifact.write_bytes(content)
        package['artifacts'][-1]['sha256'] = hashlib.sha256(content).hexdigest()
        write_manifest(package, tmp_path)
        path.write_text(json.dumps(package))
        run = subprocess.run([sys.executable, str(BASE / 'validate_package.py'), str(path)],
                             capture_output=True, text=True)
        return run.returncode, json.loads(run.stdout)

    valid = json.loads((BASE / 'examples/authority-path.json').read_text())['authority']
    assert intake(valid)[1]['errors'] == []
    code, record = intake({'type': 'authority'})
    assert code == 1 and any('artifact schema mismatch: authority.json' in e for e in record['errors'])
    code, record = intake(b'{"type":"authority",')
    assert code == 1 and 'invalid JSON artifact: authority.json' in record['errors']
    # The package may carry non-GAAM JSON; no schema or semantics are inferred for it.
    assert intake({'type': 'unregistered-extension', 'data': {'purpose': 'example'}})[1]['errors'] == []


def test_package_effective_period_is_required_and_nonempty_at_the_cli(tmp_path):
    base = example()
    (tmp_path / "declared-parameters.json").write_bytes(
        (BASE / "examples/declared-parameters.json").read_bytes())
    write_manifest(base, tmp_path)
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
    historical['artifacts'] = [historical['artifacts'][0]]
    historical["artifacts"][0].pop("sha256")
    assert Draft202012Validator(schema).is_valid(historical)
    assert module.check(historical)


def test_structural_period_check_does_not_claim_current_applicability():
    expired = example()
    expired["effectiveUntil"] = "2026-12-02T00:00:00Z"
    assert module.check(expired, BASE / "examples") == []
    # The CLI has no trusted evaluation time or authenticated current package state.
    # A passing interval comparison cannot establish an operative package.
