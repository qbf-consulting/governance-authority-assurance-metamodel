"""Run the versioned observations through the candidate's actual CLI entry points."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

BASE = Path(__file__).resolve().parents[1] / "candidate/v0.10.0"
PACK = json.loads((BASE / "time-replay-scenarios.json").read_text())
REQUIREMENTS = {"GAAM-TIME-001", "GAAM-TIME-002", "GAAM-TIME-003",
                "GAAM-TIME-004", "GAAM-RUN-010", "GAAM-RUN-011"}
CONSUMERS = {"check_unenforced_decision.py", "check_effect_binding.py"}
EXAMPLES = {"unenforced-decision.json", "effect-binding.json"}


def test_scenario_pack_scope_and_gap_labels():
    assert PACK["id"] == "gaam:time-replay-observations:0.10.0"
    assert PACK["status"] == "candidate-partial-consumer-observations"
    scenarios = PACK["scenarios"]
    assert len({case["id"] for case in scenarios}) == len(scenarios)
    assert set().union(*(set(case["requirements"]) for case in scenarios)) == REQUIREMENTS
    assert all(set(case["requirements"]) <= REQUIREMENTS for case in scenarios)
    assert all(case["consumer"] in CONSUMERS and case["example"] in EXAMPLES
               and case["interpretation"] in {"partial-observation", "gap-demonstration"}
               for case in scenarios)
    for requirement in ("GAAM-TIME-003", "GAAM-TIME-004", "GAAM-RUN-010", "GAAM-RUN-011"):
        assert any(requirement in case["requirements"] and case["interpretation"] == "gap-demonstration"
                   for case in scenarios)


@pytest.mark.parametrize("case", PACK["scenarios"], ids=lambda case: case["id"])
def test_candidate_cli_scenario(case):
    payload = json.loads((BASE / "examples" / case["example"]).read_text())
    for change in case["changes"]:
        keys = change["path"].split("/")[1:]
        assert keys and all(key and "~" not in key for key in keys)
        target = payload
        for key in keys[:-1]:
            target = target[key]
        assert keys[-1] in target
        if change["op"] == "replace":
            target[keys[-1]] = change["value"]
        else:
            assert change["op"] == "remove" and "value" not in change
            del target[keys[-1]]
    if case["id"] == "single-use-replayed":
        assert payload["receipt"]["maxUses"] == 1
        assert case["repeat"] == 2
    if case["id"] == "near-expiry-without-skew":
        assert "clockSkew" not in payload
    for _ in range(case.get("repeat", 1)):
        run = subprocess.run([sys.executable, str(BASE / case["consumer"])],
                             input=json.dumps(payload), text=True, capture_output=True, check=True)
        assert json.loads(run.stdout) == case["expected"]
    if case["interpretation"] == "gap-demonstration":
        assert case["expected"]["assessmentState"].startswith("unverified-")
