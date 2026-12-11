"""Draft report consumer contract; structural acceptance is not assurance."""
import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'candidate/v0.10.0'
OLD = json.loads((ROOT / 'implementation-reports/implementation-report.schema.json').read_text())
NEW = json.loads((BASE / 'schemas/implementation-report.schema.json').read_text())
EXAMPLE = json.loads((ROOT / 'implementation-reports/examples/illustrative-report.json').read_text())


def validator(schema):
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def candidate_report():
    report = copy.deepcopy(EXAMPLE)
    report['gaamVersion'] = '0.10.0'
    report['profiles'] = [p.replace(':0.9.0', ':0.10.0') for p in report['profiles']]
    report['evidenceLevel'] = 'L0'
    report['knownDivergences'] = []
    report['claimBoundary']['conclusion'] = 'Synthetic draft structure only; no v0.10 conformance claim.'
    return report


def test_versioned_report_contract_and_profile_registry():
    assert NEW['$id'] != OLD['$id']
    manifests = {json.loads(p.read_text())['id'] for p in (BASE / 'profiles/manifests').glob('*.json')}
    assert set(NEW['properties']['profiles']['items']['enum']) == manifests
    report = candidate_report()
    assert list(validator(NEW).iter_errors(report)) == []
    assert list(validator(OLD).iter_errors(EXAMPLE)) == []
    assert list(validator(NEW).iter_errors(EXAMPLE))
    assert list(validator(OLD).iter_errors(report))


def test_missing_conflict_record_wrong_edition_and_false_l4_fail():
    v = validator(NEW)
    report = candidate_report()
    for mutation in (
        lambda x: x.pop('knownDivergences'),
        lambda x: x.update(gaamVersion='0.9.0'),
        lambda x: x.update(profiles=['gaam:profile:foundation:0.9.0']),
        lambda x: x.update(evidenceLevel='L4'),  # illustrative report is self-assessed
        lambda x: x.update(unrecognisedCoreField=True),
    ):
        altered = copy.deepcopy(report)
        mutation(altered)
        assert list(v.iter_errors(altered))


def test_divergence_requires_source_and_impact_but_does_not_prove_completeness():
    v = validator(NEW)
    report = candidate_report()
    entry = {
        'sourceEdition': '0.9.0',
        'schemaId': OLD['$id'], 'requirementId': 'GAAM-DEL-004',
        'interpretation': 'Use the more restrictive text obligation.',
        'impact': 'The historical closed schema cannot carry originatingPrincipal.',
        'status': 'open',
    }
    report['knownDivergences'] = [entry]
    assert list(v.iter_errors(report)) == []
    for key, value in (('schemaId', 'not a URI'), ('impact', ''), ('status', 'passed')):
        altered = copy.deepcopy(report)
        altered['knownDivergences'][0][key] = value
        assert list(v.iter_errors(altered))
    # Empty disclosure is structurally legal; no schema can prove all conflicts were found.
    report['knownDivergences'] = []
    assert list(v.iter_errors(report)) == []


def test_schema_valid_l4_label_with_failed_result_is_not_conformance():
    report = candidate_report()
    report['evidenceLevel'] = 'L4'
    report['independence']['classification'] = 'independent'
    assert report['results'][2]['status'] == 'fail'
    # A report may document failure; structural validation cannot authorize its claim.
    assert list(validator(NEW).iter_errors(report)) == []
