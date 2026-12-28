"""Draft redress shapes preserve historical contracts and reject false completion."""
import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'candidate/v0.10.0'
NOW = '2026-12-11T12:00:00Z'


def validator(name, historical=False):
    path = (ROOT / 'schemas' if historical else BASE / 'schemas') / f'{name}.schema.json'
    schema = json.loads(path.read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker()), schema


def remedy():
    return {'id':'remedy1','type':'remedy','trigger':'systemic-detection',
            'authority':'review-authority','remedyType':'stop','status':'pending',
            'evidence':['threshold-observation']}


def appeal():
    return {'id':'appeal1','type':'appeal','decision':'decision1',
            'appellant':'person1','grounds':['contrary-evidence'],
            'reviewBody':'body1','status':'submitted','submittedAt':NOW}


def test_pending_systemic_remedy_and_appeal_trigger_are_distinct():
    current,_ = validator('remedy')
    frozen,_ = validator('remedy', historical=True)
    assert list(current.iter_errors(remedy())) == []
    assert list(frozen.iter_errors(remedy()))  # Frozen schema requires an appeal and completion.
    x = remedy()
    x['trigger'] = 'appeal'
    assert list(current.iter_errors(x))
    x.update(appeal='appeal1', originalDecision='decision1')
    assert list(current.iter_errors(x)) == []
    x['completedAt'] = NOW
    assert list(current.iter_errors(x))  # Pending is not completed.


def test_completed_remedy_needs_timestamp_and_pending_is_not_completed():
    v,_ = validator('remedy')
    x = remedy()
    x['status'] = 'completed'
    assert list(v.iter_errors(x))
    x['completedAt'] = NOW
    assert list(v.iter_errors(x))  # A timestamp alone cannot establish a linked completion.
    x['originalDecision'] = 'decision1'
    assert list(v.iter_errors(x))
    x['originalEffect'] = 'effect1'
    assert list(v.iter_errors(x)) == []
    historical,_ = validator('remedy', historical=True)
    assert list(historical.iter_errors(x))  # No retroactive field in frozen 0.9.
    for field in ('originalDecision', 'originalEffect'):
        incomplete = copy.deepcopy(x)
        del incomplete[field]
        assert list(v.iter_errors(incomplete))
    x['completedAt'] = 'yesterday-ish'
    assert list(v.iter_errors(x))


def test_completed_remedy_with_invented_links_is_only_structurally_valid():
    v, _ = validator('remedy')
    x = remedy()
    x.update(status='completed', completedAt=NOW,
             originalDecision='invented-decision', originalEffect='invented-effect')
    assert list(v.iter_errors(x)) == []
    # No decision/effect resolver or execution record was supplied; schema
    # validity alone cannot establish GAAM-APR-003 linked completion.
    x.pop('originalEffect')
    assert list(v.iter_errors(x))


def test_appeal_outcome_and_decision_time_are_bound_to_terminal_status():
    current,_ = validator('appeal')
    frozen,_ = validator('appeal', historical=True)
    assert list(current.iter_errors(appeal())) == []
    assert list(frozen.iter_errors(appeal()))
    x = appeal()
    x['status'] = 'upheld'
    assert list(current.iter_errors(x))
    x.update(decidedAt=NOW, outcome='dismissed')
    assert list(current.iter_errors(x))  # Contradictory status/outcome.
    x['outcome'] = 'upheld'
    assert list(current.iter_errors(x)) == []
    x['status'] = 'submitted'
    assert list(current.iter_errors(x))  # A submitted appeal cannot assert an outcome.
    x.pop('outcome')
    assert list(current.iter_errors(x))  # Nor can it claim a decision time.
    x.pop('decidedAt')
    assert list(current.iter_errors(x)) == []


def test_vocabularies_and_extensions_do_not_rewrite_core_state():
    for name, specimen, vocab in (('appeal', appeal(), 'appeal-states'),
                                  ('remedy', remedy(), 'remedy-states')):
        v,schema = validator(name)
        values=json.loads((BASE/'vocabularies'/f'{vocab}.json').read_text())['values']
        assert schema['properties']['status']['enum'] == values
        specimen['extensions']={'https://example.org/overrideStatus':'completed'}
        assert list(v.iter_errors(specimen)) == []
        specimen['status']='active'  # Historical lifecycle token is not a redress outcome.
        assert list(v.iter_errors(specimen))
        specimen['extensions']={'overrideStatus':'completed'}
        assert list(v.iter_errors(specimen))
