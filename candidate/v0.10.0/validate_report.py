#!/usr/bin/env python3
"""Draft report intake: structural and local evidence integrity, never acceptance."""
import argparse
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from validate_claim import MANIFESTS, MANIFESTS_VALID
from validate_parameters import parse_json

BASE = Path(__file__).resolve().parent
REPORT_SCHEMA = json.loads((BASE / 'schemas/implementation-report.schema.json').read_text())
MANIFEST_SCHEMA = json.loads((BASE / 'schemas/evidence-manifest.schema.json').read_text())
REQUIREMENTS = {r['id'] for r in json.loads((BASE / 'requirement-traceability.json').read_text())['requirements']}


def inside(root, relative):
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError('path must be relative')
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError('path unavailable or outside evidence root')
    return path


def inspect(root, report_path):
    """Return reproducible structural defects; no governance judgment is made."""
    errors = []
    try:
        report = parse_json(inside(root, report_path).read_text())
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return ['REPORT_UNAVAILABLE_OR_INVALID']
    v = Draft202012Validator(REPORT_SCHEMA, format_checker=FormatChecker())
    if list(v.iter_errors(report)):
        return ['REPORT_SCHEMA_INVALID']
    if not MANIFESTS_VALID:
        return ['MANIFEST_CONTRACT_INVALID']
    if report['reportStatus'] == 'accepted':
        errors.append('ACCEPTANCE_NOT_SUPPORTED')
    elif report['reportStatus'] not in {'submitted', 'structurally-valid'}:
        errors.append('LIFECYCLE_STATUS_NOT_SUPPORTED')
    declared = set(report['requirementsEvaluated'])
    if declared - REQUIREMENTS:
        errors.append('UNKNOWN_REQUIREMENT')
    mapped = set().union(*(MANIFESTS[profile]['requirements'] for profile in report['profiles']))
    if declared - mapped:
        errors.append('REQUIREMENT_OUTSIDE_REPORTED_PROFILES')
    results = report['results']
    ids = [r['resultId'] for r in results]
    if len(ids) != len(set(ids)):
        errors.append('DUPLICATE_RESULT')
    if {r['requirementId'] for r in results} != declared:
        errors.append('RESULT_COVERAGE_MISMATCH')
    for r in results:
        if r['status'] == 'pass' and not r['evidenceIds']:
            errors.append('PASS_WITHOUT_EVIDENCE')
    try:
        manifest = parse_json(inside(root, report['evidenceManifest']).read_text())
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return sorted(set(errors + ['MANIFEST_UNAVAILABLE_OR_INVALID']))
    if list(Draft202012Validator(MANIFEST_SCHEMA, format_checker=FormatChecker()).iter_errors(manifest)):
        return sorted(set(errors + ['MANIFEST_SCHEMA_INVALID']))
    if manifest['reportId'] != report['reportId']:
        errors.append('MANIFEST_REPORT_MISMATCH')
    artifacts = manifest['artifacts']
    evidence_ids = [a['evidenceId'] for a in artifacts]
    if len(evidence_ids) != len(set(evidence_ids)):
        errors.append('DUPLICATE_EVIDENCE')
    by_id = {a['evidenceId']: a for a in artifacts}
    for artifact in artifacts:
        try:
            content = inside(root, artifact['path']).read_bytes()
            if hashlib.sha256(content).hexdigest() != artifact['sha256']:
                errors.append('EVIDENCE_DIGEST_MISMATCH')
        except (OSError, ValueError, TypeError):
            errors.append('EVIDENCE_UNAVAILABLE_OR_OUTSIDE_ROOT')
    for result in results:
        for eid in result['evidenceIds']:
            artifact = by_id.get(eid)
            if artifact is None:
                errors.append('EVIDENCE_REFERENCE_MISSING')
            elif result['requirementId'] not in artifact['supports']:
                errors.append('EVIDENCE_SUBJECT_MISMATCH')
    return sorted(set(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', help='Report path relative to the evidence root')
    parser.add_argument('--root', type=Path, default=BASE.parents[1], help='Local evidence root')
    args = parser.parse_args()
    errors = inspect(args.root, args.report)
    print(json.dumps({'structurallyConsistent': not errors, 'errors': errors,
                      'assessmentState': 'author-side-structure-only'}))
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
