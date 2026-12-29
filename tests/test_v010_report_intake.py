"""Exercise the candidate CLI with an isolated copy of repository report evidence."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from test_v010_report import candidate_report, ROOT

CLI = ROOT / 'candidate/v0.10.0/validate_report.py'
REL = Path('implementation-reports/examples')


def setup(tmp_path):
    report = candidate_report()
    manifest = json.loads((ROOT / REL / 'illustrative-evidence-manifest.json').read_text())
    manifest['gaamVersion'] = '0.10.0'
    evidence = (ROOT / REL / 'illustrative-evidence.txt').read_bytes()
    destination = tmp_path / REL
    destination.mkdir(parents=True, exist_ok=True)
    (destination / 'illustrative-evidence.txt').write_bytes(evidence)
    (destination / 'illustrative-evidence-manifest.json').write_text(json.dumps(manifest))
    (destination / 'illustrative-report.json').write_text(json.dumps(report))
    return report, manifest, destination


def run(tmp_path, report=REL / 'illustrative-report.json'):
    result = subprocess.run([sys.executable, str(CLI), str(report), '--root', str(tmp_path)],
                            capture_output=True, text=True)
    return result.returncode, json.loads(result.stdout)


def save(directory, report, manifest):
    (directory / 'illustrative-report.json').write_text(json.dumps(report))
    (directory / 'illustrative-evidence-manifest.json').write_text(json.dumps(manifest))


def test_real_example_migrated_in_isolation_is_only_structurally_consistent(tmp_path):
    report, manifest, directory = setup(tmp_path)
    code, result = run(tmp_path)
    assert code == 0
    assert result == {'structurallyConsistent': True, 'errors': [],
                      'assessmentState': 'author-side-structure-only'}
    assert any(r['status'] == 'fail' for r in report['results'])
    report['gaamVersion'] = '0.9.0'
    save(directory, report, manifest)
    assert run(tmp_path)[1]['errors'] == ['REPORT_SCHEMA_INVALID']


def test_evidence_tamper_missing_and_subject_substitution_fail(tmp_path):
    report, manifest, directory = setup(tmp_path)
    (directory / 'illustrative-evidence.txt').write_text('tampered')
    assert 'EVIDENCE_DIGEST_MISMATCH' in run(tmp_path)[1]['errors']
    (directory / 'illustrative-evidence.txt').unlink()
    assert 'EVIDENCE_UNAVAILABLE_OR_OUTSIDE_ROOT' in run(tmp_path)[1]['errors']
    (directory / 'illustrative-evidence.txt').write_bytes((ROOT / REL / 'illustrative-evidence.txt').read_bytes())
    manifest['artifacts'][0]['supports'] = ['GAAM-LIFE-001']
    save(directory, report, manifest)
    assert 'EVIDENCE_SUBJECT_MISMATCH' in run(tmp_path)[1]['errors']
    manifest['artifacts'][0]['supports'] = ['GAAM-AUTH-001']
    manifest['reportId'] = 'GAAM-IR-SUBSTITUTED'
    save(directory, report, manifest)
    assert 'MANIFEST_REPORT_MISMATCH' in run(tmp_path)[1]['errors']


def test_conflicting_duplicate_json_members_cannot_pass_report_or_manifest_intake(tmp_path):
    report, manifest, directory = setup(tmp_path)
    report_path = directory / 'illustrative-report.json'
    report_path.write_text(report_path.read_text().replace(
        '"gaamVersion": "0.10.0"', '"gaamVersion": "0.9.0", "gaamVersion": "0.10.0"', 1))
    assert run(tmp_path) == (1, {'structurallyConsistent': False,
                                'errors': ['REPORT_UNAVAILABLE_OR_INVALID'],
                                'assessmentState': 'author-side-structure-only'})
    save(directory, report, manifest)
    manifest_path = directory / 'illustrative-evidence-manifest.json'
    manifest_path.write_text(manifest_path.read_text().replace(
        '"gaamVersion": "0.10.0"', '"gaamVersion": "0.9.0", "gaamVersion": "0.10.0"', 1))
    assert run(tmp_path) == (1, {'structurallyConsistent': False,
                                'errors': ['MANIFEST_UNAVAILABLE_OR_INVALID'],
                                'assessmentState': 'author-side-structure-only'})
    save(directory, report, manifest)
    report_path.write_text(report_path.read_text().replace(
        '"reportId":', '"reportId": "GAAM-IR-FORGED", "reportId":', 1))
    assert run(tmp_path)[1]['errors'] == ['REPORT_UNAVAILABLE_OR_INVALID']
    save(directory, report, manifest)
    manifest_path.write_text(manifest_path.read_text().replace(
        '"sha256":', '"untrustedNumber": NaN, "sha256":', 1))
    assert run(tmp_path)[1]['errors'] == ['MANIFEST_UNAVAILABLE_OR_INVALID']


def test_missing_result_empty_pass_and_self_asserted_acceptance_fail(tmp_path):
    report, manifest, directory = setup(tmp_path)
    report['results'].pop()
    save(directory, report, manifest)
    assert 'RESULT_COVERAGE_MISMATCH' in run(tmp_path)[1]['errors']
    report, manifest, _ = setup(tmp_path)
    report['results'][0]['evidenceIds'] = []
    save(directory, report, manifest)
    assert 'PASS_WITHOUT_EVIDENCE' in run(tmp_path)[1]['errors']
    report, manifest, _ = setup(tmp_path)
    report['reportStatus'] = 'accepted'
    save(directory, report, manifest)
    assert 'ACCEPTANCE_NOT_SUPPORTED' in run(tmp_path)[1]['errors']


def test_evidence_or_review_lifecycle_cannot_be_laundered_through_structural_intake(tmp_path):
    report, manifest, directory = setup(tmp_path)
    for status in ('evidence-complete', 'reviewed', 'superseded'):
        report['reportStatus'] = status
        save(directory, report, manifest)
        code, result = run(tmp_path)
        assert code == 1
        assert result == {'structurallyConsistent': False,
                          'errors': ['LIFECYCLE_STATUS_NOT_SUPPORTED'],
                          'assessmentState': 'author-side-structure-only'}
    report['reportStatus'] = 'structurally-valid'
    save(directory, report, manifest)
    assert run(tmp_path)[1] == {'structurallyConsistent': True, 'errors': [],
                                'assessmentState': 'author-side-structure-only'}


def test_path_escape_and_unknown_requirement_fail_closed(tmp_path):
    report, manifest, directory = setup(tmp_path)
    assert run(tmp_path, '../outside.json')[1]['errors'] == ['REPORT_UNAVAILABLE_OR_INVALID']
    manifest['artifacts'][0]['path'] = '../outside.txt'
    save(directory, report, manifest)
    assert 'EVIDENCE_UNAVAILABLE_OR_OUTSIDE_ROOT' in run(tmp_path)[1]['errors']
    manifest['artifacts'][0]['path'] = str(REL / 'illustrative-evidence.txt')
    report['requirementsEvaluated'][0] = 'GAAM-UNKNOWN-999'
    save(directory, report, manifest)
    assert 'UNKNOWN_REQUIREMENT' in run(tmp_path)[1]['errors']


def test_known_requirement_outside_reported_profiles_is_rejected(tmp_path):
    report, manifest, directory = setup(tmp_path)
    unrelated = 'GAAM-AGT-023'
    assert unrelated not in json.loads((ROOT / 'candidate/v0.10.0/profiles/manifests/foundation.json').read_text())['requirements']
    report['requirementsEvaluated'][0] = unrelated
    report['results'][0]['requirementId'] = unrelated
    manifest['artifacts'][0]['supports'] = [unrelated]
    save(directory, report, manifest)
    code, result = run(tmp_path)
    assert code == 1
    assert result['errors'] == ['REQUIREMENT_OUTSIDE_REPORTED_PROFILES']
    assert result['assessmentState'] == 'author-side-structure-only'


def test_report_intake_rejects_same_version_dependency_substitution(tmp_path):
    report, manifest, directory = setup(tmp_path)
    candidate = tmp_path / 'candidate'
    shutil.copytree(CLI.parent, candidate)
    profile = candidate / 'profiles/manifests/delegated-authority.json'
    data = json.loads(profile.read_text())
    data['dependencies'] = []
    profile.write_text(json.dumps(data))
    run = subprocess.run([sys.executable, str(candidate / 'validate_report.py'),
                          str(REL / 'illustrative-report.json'), '--root', str(tmp_path)],
                         capture_output=True, text=True)
    assert run.returncode == 1
    assert json.loads(run.stdout) == {
        'structurallyConsistent': False, 'errors': ['MANIFEST_CONTRACT_INVALID'],
        'assessmentState': 'author-side-structure-only'}


def test_symlink_to_external_evidence_is_not_admitted(tmp_path):
    report, manifest, directory = setup(tmp_path)
    external = tmp_path.parent / (tmp_path.name + '-external-evidence.txt')
    external.write_bytes((directory / 'illustrative-evidence.txt').read_bytes())
    (directory / 'illustrative-evidence.txt').unlink()
    (directory / 'illustrative-evidence.txt').symlink_to(external)
    assert 'EVIDENCE_UNAVAILABLE_OR_OUTSIDE_ROOT' in run(tmp_path)[1]['errors']
