"""The edition-wide review can enter promotion without a fictitious FE ID."""
import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
ISSUE = 'https://github.com/qbf-consulting/governance-authority-assurance-metamodel/issues/135'


def test_candidate_requires_exactly_one_proposal_source():
    schema = json.loads((ROOT / 'governance/promotion/promotion-candidate.schema.json').read_text())
    candidate = json.loads((ROOT / 'governance/promotion/examples/illustrative-promotion.json').read_text())
    validator = Draft202012Validator(schema)
    assert validator.is_valid(candidate)  # Existing FE candidates retain their contract.
    review = copy.deepcopy(candidate)
    review.pop('enhancementId')
    review['sourceReviewIssue'] = ISSUE
    assert validator.is_valid(review)
    review['enhancementId'] = 'FE-003'
    assert not validator.is_valid(review)
    review.pop('sourceReviewIssue')
    review.pop('enhancementId')
    assert not validator.is_valid(review)
