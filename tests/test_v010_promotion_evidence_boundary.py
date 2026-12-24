"""Candidate deferral must remain explicit in any accepted v0.10 decision."""
import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]


def test_accepted_v010_decision_discloses_external_evidence_state():
    schema = json.loads((ROOT / 'governance/promotion/promotion-decision.schema.json').read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    example = json.loads((ROOT / 'governance/promotion/examples/illustrative-decision.json').read_text())
    assert validator.is_valid(example)  # Historical deferred records retain their shape.
    candidate = copy.deepcopy(example)
    candidate.update(decision='accepted', targetVersion='0.10.0', releaseImpact='release-required')
    assert not validator.is_valid(candidate)
    candidate['evidenceDisposition'] = {
        'independentImplementation': 'unverified',
        'independentEvaluation': 'unverified',
        'interoperability': 'unverified',
        'limitations': ['No independent implementation or evaluation is claimed.'],
    }
    assert validator.is_valid(candidate)  # Explicitly deferred evidence is representable.
    candidate['evidenceDisposition']['interoperability'] = 'satisfied'
    assert not validator.is_valid(candidate)  # A gate state cannot masquerade as evidence.
    candidate['evidenceDisposition']['interoperability'] = 'unverified'
    candidate['evidenceDisposition']['limitations'] = []
    assert not validator.is_valid(candidate)
