"""All candidate consumer entry points reject ambiguous input before assessment."""
import json
import subprocess
import sys
from pathlib import Path

from test_v010_claim_links import bundle

BASE = Path(__file__).resolve().parents[1] / "candidate/v0.10.0"


def invoke(script, payload):
    run = subprocess.run([sys.executable, str(BASE / script)], input=payload,
                         text=True, capture_output=True, check=True)
    return json.loads(run.stdout)


def test_claim_bundle_rejects_conflicting_target_in_raw_json():
    raw = json.dumps(bundle())
    assert '"target": "agent"' in raw
    ambiguous = raw.replace('"target": "agent"',
                            '"target": "framework", "target": "agent"', 1)
    assert invoke("validate_claim.py", raw)["structurallyConsistent"] is True
    assert json.loads(ambiguous) == json.loads(raw)  # A last-value parser would report success.
    result = invoke("validate_claim.py", ambiguous)
    assert result["structurallyConsistent"] is False
    assert result["errors"] == ["INVALID_BUNDLE"]


def test_agent_binding_rejects_conflicting_state_digest_in_raw_json():
    raw = (BASE / "examples/agent-binding.json").read_text()
    assert invoke("check_agent_binding.py", raw)["agentBindingConsistent"] is True
    assert '"delegateStateDigest"' in raw
    ambiguous = raw.replace('"delegateStateDigest":',
                            '"delegateStateDigest": "' + '0' * 64 + '", "delegateStateDigest":', 1)
    assert json.loads(ambiguous) == json.loads(raw)
    result = invoke("check_agent_binding.py", ambiguous)
    assert result["agentBindingConsistent"] is False
    assert result["reason"] == "INDETERMINATE"


def test_unenforced_decision_rejects_conflicting_outcome_in_raw_json():
    raw = (BASE / "examples/unenforced-decision.json").read_text()
    assert invoke("check_unenforced_decision.py", raw)["unenforcedDecisionConsistent"] is True
    assert '"outcome": "permit"' in raw
    ambiguous = raw.replace('"outcome": "permit"',
                            '"outcome": "deny", "outcome": "permit"', 1)
    assert json.loads(ambiguous) == json.loads(raw)
    result = invoke("check_unenforced_decision.py", ambiguous)
    assert result["unenforcedDecisionConsistent"] is False
    assert result["reason"] == "INDETERMINATE"
