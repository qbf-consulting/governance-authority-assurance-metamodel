#!/usr/bin/env python3
"""Illustrative strict subset check for the limited draft structuredScope dialect.

This is not an authority or conformance decision: callers must separately verify
source authority, status, identity, time, policy and the requested effect.
"""
import json
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


SCHEMA = json.loads((Path(__file__).parent / "schemas" / "delegation.schema.json").read_text())
SCOPE_VALIDATOR = Draft202012Validator(SCHEMA["properties"]["structuredScope"], format_checker=FormatChecker())
SET_DIMENSIONS = ("effects", "resources", "purposes", "jurisdictions")
SUPPORTED = set(SET_DIMENSIONS) | {"valueCeiling", "timeWindow"}


def instant(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("offset required")
    return parsed.astimezone(timezone.utc)


def attenuates(parent, child):
    """Return (demonstrated subset, reason); unknown/ambiguous is never true."""
    if not isinstance(parent, dict) or not isinstance(child, dict):
        return False, "INVALID_SCOPE"
    if set(parent) - SUPPORTED or set(child) - SUPPORTED:
        return False, "UNKNOWN_DIMENSION"
    if list(SCOPE_VALIDATOR.iter_errors(parent)) or list(SCOPE_VALIDATOR.iter_errors(child)):
        return False, "INVALID_SCOPE"
    # No convention for absent dimensions exists in this draft. Requiring the
    # same explicit dimensions rejects both omission and ambiguous additions.
    if set(parent) != set(child):
        return False, "INCOMPARABLE_DIMENSIONS"
    for dimension in SET_DIMENSIONS:
        if dimension in parent and not set(child[dimension]) <= set(parent[dimension]):
            return False, "SCOPE_AMPLIFIED"
    if "valueCeiling" in parent:
        p, c = parent["valueCeiling"], child["valueCeiling"]
        if p["currency"] != c["currency"]:
            return False, "CURRENCY_MISMATCH"
        try:
            if Decimal(c["amount"]) > Decimal(p["amount"]):
                return False, "SCOPE_AMPLIFIED"
        except (InvalidOperation, TypeError):
            return False, "INVALID_SCOPE"
    if "timeWindow" in parent:
        try:
            p_start, p_end = (instant(parent["timeWindow"][key]) for key in ("start", "end"))
            c_start, c_end = (instant(child["timeWindow"][key]) for key in ("start", "end"))
        except (ValueError, TypeError):
            return False, "INVALID_SCOPE"
        if p_start >= p_end or c_start >= c_end:
            return False, "INVALID_SCOPE"
        if c_start < p_start or c_end > p_end:
            return False, "SCOPE_AMPLIFIED"
    return True, "ATTENUATED"


def main():
    try:
        payload = json.load(sys.stdin)
        valid, reason = attenuates(payload["parent"], payload["child"])
    except (ValueError, KeyError, TypeError):
        valid, reason = False, "INDETERMINATE"
    print(json.dumps({"attenuates": valid, "reason": reason}))


if __name__ == "__main__":
    main()
