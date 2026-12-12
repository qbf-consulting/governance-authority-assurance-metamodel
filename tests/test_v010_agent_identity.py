"""Agent-state draft structure is not proof of state or delegation binding."""
import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'candidate/v0.10.0/schemas'


def validator(path):
    schema=json.loads(path.read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema,format_checker=FormatChecker())


def agent():
    return {'id':'agent1','type':'agent-governance-identity','principal':'p1','operator':'op1',
            'provider':'provider1','model':'model-a','modelVersion':'2026-12','tools':['pay'],
            'instructionsDigest':'a'*64,'toolsetDigest':'b'*64,'stateDigest':'c'*64,
            'memoryConfiguration':'bounded-memory-v1','accountableParties':['op1'],
            'policyVersion':'policy2','executionEnvironment':'sandbox1','status':'active'}


def test_candidate_requires_state_and_accountability_fields_without_changing_frozen_schema():
    new=validator(BASE/'agent-governance-identity.schema.json')
    old=validator(ROOT/'schemas/agent-governance-identity.schema.json')
    valid=agent()
    assert list(new.iter_errors(valid)) == []
    assert list(old.iter_errors(valid))
    for key in ('modelVersion','instructionsDigest','toolsetDigest','stateDigest',
                'memoryConfiguration','accountableParties'):
        x=copy.deepcopy(valid)
        del x[key]
        assert list(new.iter_errors(x)), key
    x=copy.deepcopy(valid)
    x['stateDigest']='not-a-digest'
    assert list(new.iter_errors(x))
    x=copy.deepcopy(valid)
    x['accountableParties']=[]
    assert list(new.iter_errors(x))


def test_schema_valid_digests_do_not_prove_agent_state_or_delegation_binding():
    new=validator(BASE/'agent-governance-identity.schema.json')
    delegation=validator(BASE/'delegation.schema.json')
    x=agent()
    x['instructionsDigest']='f'*64  # A different asserted state is still structurally valid.
    assert list(new.iter_errors(x)) == []
    # A delegation can carry a different digest: schema validation does not compare subjects.
    d={'id':'d1','type':'delegation','parentAuthority':'a1','delegator':'p1',
       'delegate':'agent1','delegateKind':'agent','originatingPrincipal':'p1','delegatedScope':{},
       'structuredScope':{'effects':['pay']},'redelegation':'prohibited',
       'status':'active','effectiveFrom':'2026-12-11T12:00:00Z',
       'effectiveUntil':'2026-12-11T13:00:00Z','propagation':'immediate',
       'accountableParties':['op1'],'acceptance':{'by':'agent1','at':'2026-12-11T12:00:00Z'},
       'delegateStateDigest':'d'*64}
    assert list(delegation.iter_errors(d)) == []
    assert d['delegateStateDigest'] != x['stateDigest']
