"""Versioned event vocabulary and state domain are structural, not transition authority."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'candidate/v0.10.0'


def validator(path):
    s=json.loads(path.read_text())
    Draft202012Validator.check_schema(s)
    return Draft202012Validator(s,format_checker=FormatChecker()),s


def event(kind='generic',prior='active',new='suspended',type_='suspended'):
    return {'id':'evt1','type':'governance-event','artifact':'a1','artifactKind':kind,
            'eventType':type_,'priorState':prior,'newState':new,'authority':'actor1',
            'eventTime':'2026-12-11T12:00:00Z','evidence':['record1']}


def test_versioned_event_types_states_and_historical_boundary():
    new,schema=validator(BASE/'schemas/governance-event.schema.json')
    old,_=validator(ROOT/'schemas/governance-event.schema.json')
    assert list(new.iter_errors(event())) == []
    assert list(old.iter_errors(event()))
    assert schema['properties']['eventType']['enum']==json.loads((BASE/'vocabularies/governance-event-types.json').read_text())['values']
    x=event('appeal',None,'submitted','appeal-submitted')
    assert list(new.iter_errors(x)) == []
    x=event('remedy',None,'pending','remedy-initiated')
    assert list(new.iter_errors(x)) == []
    x['newState']='upheld'
    assert list(new.iter_errors(x))
    x=event('remedy',None,'pending','appeal-submitted')
    assert list(new.iter_errors(x))  # Event family cannot be substituted.
    x=event('remedy','pending','completed','remedy-completed')
    assert list(new.iter_errors(x)) == []
    x['priorState']=None
    assert list(new.iter_errors(x))


def test_missing_evidence_bad_time_and_unknown_event_fail():
    v,_=validator(BASE/'schemas/governance-event.schema.json')
    for change in ({'evidence':[]},{'eventTime':'yesterday-ish'},
                   {'eventType':'self-authorized'},{'artifactKind':'unknown'},
                   {'priorState':'upheld'}):
        x=event()
        x.update(change)
        assert list(v.iter_errors(x)),change


def test_schema_valid_transition_can_still_lack_authority_or_sequence():
    v,_=validator(BASE/'schemas/governance-event.schema.json')
    x=event(prior='revoked',new='active',type_='activated')
    x['authority']='unauthorized-actor'
    assert list(v.iter_errors(x)) == []
    x['extensions']={'https://example.org/overrideAuthority':True}
    assert list(v.iter_errors(x)) == []
    assert x['authority']=='unauthorized-actor'
