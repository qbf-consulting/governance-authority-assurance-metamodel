#!/usr/bin/env python3
"""Candidate-only revocation/time gate for an issued but unenforced receipt."""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scope import instant
from validate_parameters import parse_json

BASE = Path(__file__).resolve().parent


def check(payload):
    def result(okay, reason):
        return {"unenforcedDecisionConsistent": okay, "reason": reason,
                "assessmentState": "unverified-current-status-and-receipt-only"}

    required = {"receipt", "currentAuthority", "at", "statusObservedAt", "maxStatusAgeSeconds"}
    if not isinstance(payload, dict) or set(payload) != required:
        return result(False, "MISSING_OR_UNKNOWN_INPUT")
    receipt, authority = payload["receipt"], payload["currentAuthority"]
    for name, artifact in (("decision-receipt", receipt), ("authority", authority)):
        schema = json.loads((BASE / f"schemas/{name}.schema.json").read_text())
        if list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(artifact)):
            return result(False, f"INVALID_{name.upper()}")
    if any(not isinstance(payload[key], str) or not FormatChecker().conforms(payload[key], "date-time")
           for key in ("at", "statusObservedAt")):
        return result(False, "INVALID_TIME")
    maximum = payload["maxStatusAgeSeconds"]
    if isinstance(maximum, bool) or not isinstance(maximum, int) or maximum < 0:
        return result(False, "UNDECLARED_STATUS_AGE")
    try:
        at = instant(payload["at"])
        observed = instant(payload["statusObservedAt"])
        decision = instant(receipt["decisionTime"])
        valid_until = instant(receipt["validUntil"])
        authority_start = instant(authority["effectiveFrom"])
        authority_end = instant(authority["effectiveUntil"])
    except (KeyError, TypeError, ValueError, AttributeError):
        return result(False, "UNBOUNDED_OR_INVALID_TIME")
    if not (authority_start <= decision < authority_end):
        return result(False, "AUTHORITY_NOT_VALID_AT_DECISION")
    if not (decision <= at < valid_until and authority_start <= at < authority_end):
        return result(False, "EXPIRED_AT_ENFORCEMENT")
    if observed > at or (at - observed).total_seconds() > maximum or observed < decision:
        return result(False, "STALE_OR_FUTURE_STATUS")
    if authority["id"] not in receipt["authority"]:
        return result(False, "AUTHORITY_LINK_MISMATCH")
    if authority["status"] != "active":
        return result(False, "AUTHORITY_NO_LONGER_ACTIVE")
    if receipt["outcome"] not in {"permit", "permit-with-conditions", "restrict"}:
        return result(False, "NON_ADMITTING_OUTCOME")
    if receipt["outcome"] == "restrict":
        return result(False, "RESTRICTION_NOT_EVALUATED")
    if receipt["conditions"]:
        return result(False, "CONDITIONS_NOT_EVALUATED")
    return result(True, "CURRENT_STATE_STRUCTURALLY_CONSISTENT")


def main():
    try:
        outcome = check(parse_json(sys.stdin.read()))
    except (ValueError, TypeError, KeyError, AttributeError):
        outcome = {"unenforcedDecisionConsistent": False, "reason": "INDETERMINATE",
                   "assessmentState": "unverified-current-status-and-receipt-only"}
    print(json.dumps(outcome))


if __name__ == "__main__":
    main()
