#!/usr/bin/env python3
"""Single-hop candidate artifact comparison, never an effect authorization."""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scope import attenuates, instant

BASE = Path(__file__).resolve().parent


def evaluate(payload):
    def result(consistent, reason):
        return {"partialPathConsistent": consistent, "reason": reason,
                "assessmentState": "unauthenticated-artifact-comparison-only"}

    if not isinstance(payload, dict) or set(payload) != {"authority", "delegation", "at", "effect"}:
        return result(False, "MISSING_OR_UNKNOWN_INPUT")
    authority, delegation = payload["authority"], payload["delegation"]
    for name, artifact in (("authority", authority), ("delegation", delegation)):
        schema = json.loads((BASE / f"schemas/{name}.schema.json").read_text())
        if list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(artifact)):
            return result(False, f"INVALID_{name.upper()}")
    if not isinstance(payload["effect"], str) or not payload["effect"]:
        return result(False, "INVALID_EFFECT")
    if not isinstance(payload["at"], str) or not FormatChecker().conforms(payload["at"], "date-time"):
        return result(False, "INVALID_TIME")
    try:
        at = instant(payload["at"])
    except (TypeError, ValueError, AttributeError):
        return result(False, "INVALID_TIME")
    if authority["status"] != "active" or delegation["status"] != "active":
        return result(False, "INACTIVE_AUTHORITY")
    if (delegation["parentAuthority"] != authority["id"]
            or delegation["delegator"] != authority["subject"]
            or delegation["originatingPrincipal"] != authority["subject"]):
        return result(False, "AUTHORITY_LINK_MISMATCH")
    if authority["scope"] or delegation["delegatedScope"]:
        return result(False, "UNINTERPRETED_SCOPE")
    if authority["obligations"] or authority["constraints"] or delegation.get("constraints", []):
        return result(False, "UNEVALUATED_OBLIGATION_OR_CONSTRAINT")
    if delegation.get("terminationConditions"):
        return result(False, "TERMINATION_CONDITION_NOT_EVALUATED")
    if delegation["acceptance"]["by"] != delegation["delegate"]:
        return result(False, "ACCEPTANCE_ACTOR_MISMATCH")
    if "effectiveUntil" not in authority or "effectiveUntil" not in delegation:
        return result(False, "UNBOUNDED_TIME_UNPROVEN")
    try:
        parent_start, parent_end = instant(authority["effectiveFrom"]), instant(authority["effectiveUntil"])
        child_start, child_end = instant(delegation["effectiveFrom"]), instant(delegation["effectiveUntil"])
        accepted_at = instant(delegation["acceptance"]["at"])
    except (TypeError, ValueError, AttributeError):
        return result(False, "INVALID_TIME")
    if accepted_at > at:
        return result(False, "ACCEPTANCE_AFTER_ASSESSMENT")
    if (parent_start >= parent_end or child_start >= child_end
            or child_start < parent_start or child_end > parent_end
            or not (parent_start <= at < parent_end and child_start <= at < child_end)):
        return result(False, "TIME_OUTSIDE_PARENT")
    effect = payload["effect"]
    if effect not in authority["permittedEffects"] or effect in authority.get("prohibitedEffects", []):
        return result(False, "EFFECT_NOT_PERMITTED")
    okay, reason = attenuates(authority["structuredScope"], delegation["structuredScope"])
    if not okay:
        return result(False, reason)
    if effect not in delegation["structuredScope"]["effects"]:
        return result(False, "EFFECT_OUTSIDE_DELEGATION")
    for scope in (authority["structuredScope"], delegation["structuredScope"]):
        if "timeWindow" in scope:
            window = scope["timeWindow"]
            if not instant(window["start"]) <= at < instant(window["end"]):
                return result(False, "TIME_OUTSIDE_SCOPE")
    return result(True, "STRUCTURAL_SINGLE_HOP_MATCH")


def main():
    try:
        payload = json.load(sys.stdin)
        outcome = evaluate(payload)
    except (ValueError, TypeError, KeyError, AttributeError):
        outcome = {"partialPathConsistent": False, "reason": "INDETERMINATE",
                   "assessmentState": "unauthenticated-artifact-comparison-only"}
    print(json.dumps(outcome))


if __name__ == "__main__":
    main()
