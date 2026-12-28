#!/usr/bin/env python3
"""Candidate-only comparison of concrete effect bytes to an issued receipt."""
import hashlib
import json
import sys
from pathlib import Path

import rfc8785
from jsonschema import Draft202012Validator, FormatChecker

SCHEMA = json.loads((Path(__file__).parent / "schemas/decision-receipt.schema.json").read_text())


def check(payload):
    def result(okay, reason):
        return {"effectBindingConsistent": okay, "reason": reason,
                "assessmentState": "unverified-receipt-and-replay-only"}

    if not isinstance(payload, dict) or set(payload) != {"receipt", "requestedEffect", "enforcementPoint"}:
        return result(False, "MISSING_OR_UNKNOWN_INPUT")
    receipt = payload["receipt"]
    if list(Draft202012Validator(SCHEMA, format_checker=FormatChecker()).iter_errors(receipt)):
        return result(False, "INVALID_RECEIPT")
    effect = payload["requestedEffect"]
    if (not isinstance(effect, dict) or set(effect) != {"id", "parameters"}
            or not isinstance(effect["id"], str) or not effect["id"]
            or not isinstance(effect["parameters"], dict)):
        return result(False, "INVALID_EFFECT_PROJECTION")
    if not isinstance(payload["enforcementPoint"], str) or not payload["enforcementPoint"]:
        return result(False, "INVALID_ENFORCEMENT_POINT")
    if receipt["outcome"] not in {"permit", "permit-with-conditions", "restrict"}:
        return result(False, "NON_ADMITTING_OUTCOME")
    if receipt["effect"] != effect["id"] or receipt["enforcementPoint"] != payload["enforcementPoint"]:
        return result(False, "TARGET_MISMATCH")
    try:
        projection = rfc8785.dumps(effect)
    except (rfc8785.CanonicalizationError, TypeError, ValueError, OverflowError,
            UnicodeError):
        return result(False, "INVALID_EFFECT_PROJECTION")
    if hashlib.sha256(projection).hexdigest() != receipt["effectDigest"]:
        return result(False, "EFFECT_DIGEST_MISMATCH")
    if receipt["outcome"] == "restrict":
        return result(False, "RESTRICTION_NOT_EVALUATED")
    if receipt["conditions"]:
        return result(False, "CONDITIONS_NOT_EVALUATED")
    return result(True, "EFFECT_BYTES_STRUCTURALLY_CONSISTENT")


def main():
    def unique_object(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("duplicate JSON member")
            obj[key] = value
        return obj

    def reject_constant(value):
        raise ValueError("non-JSON numeric constant")

    try:
        outcome = check(json.load(sys.stdin, object_pairs_hook=unique_object,
                                  parse_constant=reject_constant))
    except (ValueError, TypeError, KeyError, AttributeError, UnicodeError):
        outcome = {"effectBindingConsistent": False, "reason": "INDETERMINATE",
                   "assessmentState": "unverified-receipt-and-replay-only"}
    print(json.dumps(outcome))


if __name__ == "__main__":
    main()
