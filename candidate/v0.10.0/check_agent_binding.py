#!/usr/bin/env python3
"""Compare a candidate delegation to a supplied agent identity, without authenticating either."""
import json
import sys
from datetime import datetime
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from validate_parameters import parse_json

BASE = Path(__file__).resolve().parent


def check(payload):
    def result(ok, reason):
        return {"agentBindingConsistent": ok, "reason": reason,
                "assessmentState": "unverified-artifact-and-current-state-only"}

    if not isinstance(payload, dict) or set(payload) != {"delegation", "agentIdentity"}:
        return result(False, "MISSING_OR_UNKNOWN_INPUT")
    for key, name in (("delegation", "delegation"), ("agentIdentity", "agent-governance-identity")):
        schema = json.loads((BASE / f"schemas/{name}.schema.json").read_text())
        if list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(payload[key])):
            return result(False, f"INVALID_{key.upper()}")
    delegation, agent = payload["delegation"], payload["agentIdentity"]
    for record in (delegation, agent):
        if "effectiveFrom" in record and "effectiveUntil" in record:
            start = datetime.fromisoformat(record["effectiveFrom"].replace("Z", "+00:00"))
            end = datetime.fromisoformat(record["effectiveUntil"].replace("Z", "+00:00"))
            if start >= end:
                return result(False, "INVALID_EFFECTIVE_INTERVAL")
    if delegation["delegateKind"] != "agent" or delegation["delegate"] != agent["id"]:
        return result(False, "DELEGATE_IDENTITY_MISMATCH")
    if delegation["status"] != "active" or agent["status"] != "active":
        return result(False, "INACTIVE_OR_REAUTHORISATION_REQUIRED")
    if delegation["delegateStateDigest"].lower() != agent["stateDigest"].lower():
        return result(False, "MATERIAL_STATE_MISMATCH")
    return result(True, "ASSERTED_STATE_STRUCTURALLY_CONSISTENT")


def main():
    try:
        outcome = check(parse_json(sys.stdin.read()))
    except (ValueError, TypeError, KeyError, AttributeError):
        outcome = {"agentBindingConsistent": False, "reason": "INDETERMINATE",
                   "assessmentState": "unverified-artifact-and-current-state-only"}
    print(json.dumps(outcome))


if __name__ == "__main__":
    main()
