"""The author-side grouped review must not silently omit a triage ID."""
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1] / 'candidate/v0.10.0'


def test_release_materiality_review_covers_each_unassessed_gap_once():
    gaps = json.loads((ROOT / 'evidence-triage.json').read_text())['gaps']
    expected = {row['id'] for row in gaps if row['reviewWave'] == 'unassessed'}
    review = (ROOT / 'release-materiality-review.md').read_text()
    table = review.split('| Obligation group and exact IDs', 1)[1].split('## Release consequence', 1)[0]
    identifiers = re.findall(r'`(GAAM-[A-Z]+-\d{3})`', table)
    assert len(identifiers) == len(expected) == 109
    assert set(identifiers) == expected
