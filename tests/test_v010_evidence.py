"""Evidence structure cannot authenticate an issuer or prove a claim."""
import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'candidate/v0.10.0/schemas'
NOW='2026-12-11T12:00:00Z'


def validator(path):
    schema=json.loads(path.read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema,format_checker=FormatChecker()),schema


def evidence():
    return {'id':'e1','type':'evidence','subject':'agent1','claim':'authorized-pay',
            'source':'tool-output-1','issuer':'agent-provider','provenance':['source-check-1'],
            'collectedAt':NOW,'status':'active','confidentiality':'restricted-to-reviewers',
            'integrity':{'alg':'sha-256','canonicalization':'RFC8785','digest':'a'*64}}


def test_candidate_requires_issuer_integrity_and_confidentiality():
    current,schema=validator(BASE/'evidence.schema.json')
    frozen,_=validator(ROOT/'schemas/evidence.schema.json')
    assert list(current.iter_errors(evidence())) == []
    assert list(frozen.iter_errors(evidence()))
    receipt=json.loads((BASE/'decision-receipt.schema.json').read_text())
    assert schema['properties']['integrity'] == receipt['properties']['integrity']
    for field in ('issuer','integrity','confidentiality'):
        x=evidence()
        del x[field]
        assert list(current.iter_errors(x)),field
    x=evidence()
    x['integrity']['digest']='not-a-digest'
    assert list(current.iter_errors(x))
    x=evidence()
    x['collectedAt']='yesterday-ish'
    assert list(current.iter_errors(x))


def test_valid_metadata_can_still_describe_forged_stale_or_false_evidence():
    v,_=validator(BASE/'evidence.schema.json')
    x=evidence()
    x['issuer']='unverified-issuer-claim'
    x['claim']='false-claim'
    x['collectedAt']='2020-01-01T00:00:00Z'
    x['integrity']['digest']='f'*64
    assert list(v.iter_errors(x)) == []  # No bytes, signature or live status were checked.
    x['extensions']={'https://example.org/overrideIssuer':'trusted-root'}
    assert list(v.iter_errors(x)) == []
    assert x['issuer']=='unverified-issuer-claim'
    x['overrideIssuer']='trusted-root'
    assert list(v.iter_errors(x))
