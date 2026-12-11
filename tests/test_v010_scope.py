"""Raw scope pairs, including cases that would cause false authority expansion."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "candidate" / "v0.10.0" / "scope.py"


def evaluate(parent, child):
    output = subprocess.run(
        [sys.executable, str(CLI)], input=json.dumps({"parent": parent, "child": child}),
        text=True, capture_output=True, check=True,
    )
    return json.loads(output.stdout)


def base():
    return {
        "effects": ["pay", "refund"], "resources": ["account:1", "account:2"],
        "purposes": ["settlement"], "jurisdictions": ["IN-WB", "IN-DL"],
        "valueCeiling": {"amount": "100.00", "currency": "INR"},
    }


def test_narrowed_effect_jurisdiction_and_exact_decimal_are_accepted():
    parent = base()
    child = base()
    child["effects"] = ["pay"]
    child["jurisdictions"] = ["IN-WB"]
    child["valueCeiling"]["amount"] = "99.99"
    assert evaluate(parent, child) == {"attenuates": True, "reason": "ATTENUATED"}
    child["valueCeiling"]["amount"] = "100.00"
    assert evaluate(parent, child)["attenuates"] is True


def test_amplification_currency_and_unknown_dimension_fail():
    parent = base()
    for mutation, reason in (
        ({"effects": ["pay", "withdraw"]}, "SCOPE_AMPLIFIED"),
        ({"valueCeiling": {"amount": "100.01", "currency": "INR"}}, "SCOPE_AMPLIFIED"),
        ({"valueCeiling": {"amount": "1.00", "currency": "USD"}}, "CURRENCY_MISMATCH"),
        ({"resources": ["account:"]}, "SCOPE_AMPLIFIED"),
        ({"overrideScope": True}, "UNKNOWN_DIMENSION"),
    ):
        child = base()
        child.update(mutation)
        assert evaluate(parent, child) == {"attenuates": False, "reason": reason}


def test_omissions_and_invalid_types_cannot_succeed():
    parent = base()
    child = base()
    del child["valueCeiling"]
    assert evaluate(parent, child) == {"attenuates": False, "reason": "INCOMPARABLE_DIMENSIONS"}
    child = base()
    child["valueCeiling"]["amount"] = 10.0
    assert evaluate(parent, child) == {"attenuates": False, "reason": "INVALID_SCOPE"}
    child = base()
    child["effects"] = []
    assert evaluate(parent, child) == {"attenuates": False, "reason": "INVALID_SCOPE"}


def test_missing_parent_is_indeterminate():
    output = subprocess.run([sys.executable, str(CLI)], input=json.dumps({"child": base()}),
                            text=True, capture_output=True, check=True)
    assert json.loads(output.stdout) == {"attenuates": False, "reason": "INDETERMINATE"}


def test_time_window_uses_instants_and_half_open_bounds():
    parent = base()
    parent["timeWindow"] = {"start": "2026-12-11T10:00:00Z", "end": "2026-12-11T12:00:00Z"}
    child = base()
    child["timeWindow"] = {"start": "2026-12-11T15:30:00+05:30", "end": "2026-12-11T17:30:00+05:30"}
    assert evaluate(parent, child) == {"attenuates": True, "reason": "ATTENUATED"}
    child["timeWindow"]["end"] = "2026-12-11T12:00:01Z"
    assert evaluate(parent, child) == {"attenuates": False, "reason": "SCOPE_AMPLIFIED"}


def test_time_window_rejects_invalid_or_ambiguous_intervals():
    parent = base()
    parent["timeWindow"] = {"start": "2026-12-11T10:00:00Z", "end": "2026-12-11T12:00:00Z"}
    for start, end, reason in (
        ("2026-12-11T09:59:59Z", "2026-12-11T11:00:00Z", "SCOPE_AMPLIFIED"),
        ("2026-12-11T12:00:00Z", "2026-12-11T12:00:00Z", "INVALID_SCOPE"),
        ("2026-12-11T11:00:00Z", "2026-12-11T10:00:00Z", "INVALID_SCOPE"),
        ("2026-12-11T11:00:00", "2026-12-11T11:30:00Z", "INVALID_SCOPE"),
        ("yesterday-ish", "2026-12-11T11:30:00Z", "INVALID_SCOPE"),
    ):
        child = base()
        child["timeWindow"] = {"start": start, "end": end}
        assert evaluate(parent, child) == {"attenuates": False, "reason": reason}
    child = base()
    child["timeWindow"] = dict(parent["timeWindow"])
    parent["timeWindow"]["end"] = parent["timeWindow"]["start"]
    assert evaluate(parent, child) == {"attenuates": False, "reason": "INVALID_SCOPE"}
    del child["timeWindow"]
    assert evaluate(parent, child) == {"attenuates": False, "reason": "INCOMPARABLE_DIMENSIONS"}
