#!/usr/bin/env python3
"""Check draft claim links and scope; never report substantive conformance."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from validate_parameters import parse_json

BASE = Path(__file__).resolve().parent
SCHEMA = json.loads((BASE / "schemas" / "conformance-claim.schema.json").read_text())
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
MANIFEST_VALIDATOR = Draft202012Validator(json.loads(
    (BASE / "schemas/profile-manifest.schema.json").read_text()))
FOUNDATION = "gaam:profile:foundation:0.10.0"
LEVELS = {f"L{n}": n for n in range(5)}


def load_manifests():
    """Reject same-version manifest substitution before evaluating claim links."""
    try:
        crosswalk = json.loads((BASE / "requirement-migration.json").read_text())
        files = list((BASE / "profiles/manifests").glob("*.json"))
        expected = {}
        for row in crosswalk["requirements"]:
            for slug in row["candidateProfiles"]:
                expected.setdefault(slug, set()).add(row["id"])
        if crosswalk["candidateEdition"] != "0.10.0" or len(files) != 8 or len(expected) != 8:
            return {}, False
        manifests = {}
        for path in files:
            manifest = json.loads(path.read_text())
            slug = path.stem
            identifier = f"gaam:profile:{slug}:0.10.0"
            requirements = manifest.get("requirements", [])
            if (slug not in expected or manifest.get("id") != identifier
                    or identifier in manifests or manifest.get("version") != "0.10.0"
                    or len(requirements) != len(set(requirements))
                    or set(requirements) != expected[slug]
                    or manifest.get("dependencies") != ([] if slug == "foundation" else [FOUNDATION])
                    or not MANIFEST_VALIDATOR.is_valid(manifest)):
                return {}, False
            manifests[identifier] = manifest
        return manifests, True
    except (OSError, ValueError, TypeError, KeyError):
        return {}, False


MANIFESTS, MANIFESTS_VALID = load_manifests()


def instant(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("offset required")
    return parsed.astimezone(timezone.utc)


def inspect_claim(claim, dependencies, at, visiting=None):
    """Return observed structural/link defects, not an assurance or trust verdict."""
    if not MANIFESTS_VALID or any(not MANIFEST_VALIDATOR.is_valid(manifest) for manifest in MANIFESTS.values()):
        return ["MANIFEST_CONTRACT_INVALID"]
    visiting = set() if visiting is None else visiting
    errors = [f"SCHEMA: {e.message}" for e in VALIDATOR.iter_errors(claim)]
    if errors:
        return errors
    identifier = claim["id"]
    if identifier in visiting:
        return ["DEPENDENCY_CYCLE"]
    visiting = visiting | {identifier}
    if claim["status"] != "active":
        errors.append("CLAIM_NOT_ACTIVE")
    try:
        if not instant(claim["issuedAt"]) <= at < instant(claim["reviewBy"]):
            errors.append("CLAIM_OUTSIDE_VALIDITY")
    except ValueError:
        errors.append("INVALID_TIME")
    expected = set()
    mapped = set()
    mandatory = set()
    for profile in claim["profiles"]:
        manifest = MANIFESTS[profile]
        if claim["target"] not in manifest["conformanceTargets"]:
            errors.append(f"PROFILE_TARGET_MISMATCH: {profile}")
        expected.update(manifest["dependencies"])
        mapped.update(manifest["requirements"])
        mandatory.update(set(manifest["requirements"]) - set(manifest["permittedExclusions"]))
    exclusions = set(claim["exclusions"])
    if exclusions & mandatory or exclusions - mapped:
        errors.append("UNPERMITTED_EXCLUSION")
    if set(claim["applicableRequirements"]) != mapped - exclusions:
        errors.append("CLAIM_REQUIREMENT_SET_MISMATCH")
    declared = {entry["profile"]: entry for entry in claim["dependencyClaims"]}
    if len(declared) != len(claim["dependencyClaims"]) or set(declared) != expected:
        errors.append("DEPENDENCY_SET_MISMATCH")
    for profile in sorted(expected & set(declared)):
        reference = declared[profile]
        resolved = dependencies.get(reference["claimRef"])
        if not isinstance(resolved, dict) or resolved.get("id") != reference["claimRef"]:
            errors.append(f"DEPENDENCY_MISSING: {profile}")
            continue
        if reference["target"] != resolved.get("target") or profile not in resolved.get("profiles", []):
            errors.append(f"DEPENDENCY_SUBSTITUTED: {profile}")
            continue
        if profile == FOUNDATION and resolved.get("subjectId") != claim.get("governingFramework"):
            errors.append("UNRELATED_FRAMEWORK")
        if (claim.get("level") in LEVELS and resolved.get("level") in LEVELS
                and LEVELS[claim["level"]] > LEVELS[resolved["level"]]):
            errors.append(f"DEPENDENCY_LEVEL_FLOOR: {profile}")
        errors.extend(inspect_claim(resolved, dependencies, at, visiting))
    return errors


def main():
    try:
        bundle = parse_json(sys.stdin.read())
        at = instant(bundle["at"])
        errors = inspect_claim(bundle["claim"], bundle["dependencies"], at)
    except (ValueError, KeyError, TypeError, AttributeError):
        errors = ["INVALID_BUNDLE"]
    print(json.dumps({"structurallyConsistent": not errors, "errors": errors,
                      "assessmentState": "author-side-structure-only"}))


if __name__ == "__main__":
    main()
