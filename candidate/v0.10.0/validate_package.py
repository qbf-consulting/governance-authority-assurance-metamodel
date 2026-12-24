#!/usr/bin/env python3
"""Structural candidate package intake; local digests do not authenticate authority."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from validate_parameters import assess, canonical_json, parse_json
from validate_claim import FOUNDATION, MANIFESTS, MANIFESTS_VALID, inspect_claim, instant

BASE = Path(__file__).resolve().parent


def check(package, package_dir=None, at=None):
    schema = json.loads((BASE / "schemas/gaam-package.schema.json").read_text())
    parameter_schema = json.loads((BASE / "schemas/declared-parameters.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    registry = Registry().with_resource(parameter_schema["$id"], Resource.from_contents(parameter_schema))
    checker = FormatChecker()
    typed_schemas = {}
    for schema_path in (BASE / "schemas").glob("*.schema.json"):
        artifact_schema = json.loads(schema_path.read_text())
        artifact_type = artifact_schema.get("properties", {}).get("type", {}).get("const")
        if artifact_type:
            typed_schemas[artifact_type] = artifact_schema
    errors = [error.message for error in Draft202012Validator(
        schema, registry=registry, format_checker=checker).iter_errors(package)]
    if checker.conforms("invalid", "date-time"):
        errors.append("date-time format validation unavailable")
    if not isinstance(package, dict):
        return errors
    start, end = package.get("effectiveFrom"), package.get("effectiveUntil")
    if (isinstance(start, str) and isinstance(end, str)
            and checker.conforms(start, "date-time") and checker.conforms(end, "date-time")):
        try:
            start_at = datetime.fromisoformat(start.replace("Z", "+00:00")).astimezone(timezone.utc)
            end_at = datetime.fromisoformat(end.replace("Z", "+00:00")).astimezone(timezone.utc)
        except ValueError:
            errors.append("package effective period cannot be compared")
        else:
            if start_at >= end_at:
                errors.append("package effective period is empty or reversed")
            if at is not None and not start_at <= at < end_at:
                errors.append("package outside declared effective period")
    declarations = package.get("parameterDeclarations")
    if isinstance(declarations, dict):
        errors.extend(assess(declarations))
        if declarations.get("frameworkId") != package.get("frameworkId"):
            errors.append("parameter declaration framework mismatch")
        if declarations.get("frameworkVersion") != package.get("frameworkVersion"):
            errors.append("parameter declaration framework version mismatch")
    artifacts = package.get("artifacts")
    if isinstance(artifacts, list):
        for key in ("id", "path"):
            values = [item.get(key) for item in artifacts
                      if isinstance(item, dict) and isinstance(item.get(key), str)]
            if len(values) != len(set(values)):
                errors.append(f"duplicate artifact {key}")
    profiles = package.get("profiles")
    claims = package.get("profileClaims", [])
    valid_profiles = isinstance(profiles, list) and all(isinstance(p, str) for p in profiles)
    if valid_profiles and isinstance(claims, list):
        required = set(profiles) - {FOUNDATION}
        declared = [item.get("profile") for item in claims if isinstance(item, dict)]
        if (not all(isinstance(p, str) for p in declared)
                or set(declared) != required or len(declared) != len(set(declared))):
            errors.append("profile claim set does not match non-Foundation profiles")
    if not MANIFESTS_VALID:
        errors.append("candidate profile manifest contract invalid")
    if package_dir is not None and isinstance(package.get("artifacts"), list):
        root = package_dir.resolve()
        matching_declaration = False
        verified = {}
        for artifact in package["artifacts"]:
            if not isinstance(artifact, dict) or not isinstance(artifact.get("path"), str):
                continue
            path = root / artifact["path"]
            if not path.resolve().is_relative_to(root) or not path.is_file():
                errors.append(f"missing or escaping artifact: {artifact['path']}")
            elif isinstance(artifact.get("sha256"), str):
                content = path.read_bytes()
                if hashlib.sha256(content).hexdigest() != artifact["sha256"]:
                    errors.append(f"artifact digest mismatch: {artifact['path']}")
                elif artifact.get("mediaType") == "application/json":
                    if isinstance(artifact.get("id"), str):
                        verified[artifact["id"]] = content
                    try:
                        parsed = parse_json(content)
                    except (UnicodeDecodeError, ValueError):
                        errors.append(f"invalid JSON artifact: {artifact['path']}")
                    else:
                        matching_declaration |= canonical_json(parsed) == canonical_json(declarations)
                        if isinstance(parsed, dict) and isinstance(parsed.get("type"), str) and parsed["type"] in typed_schemas:
                            artifact_errors = list(Draft202012Validator(
                                typed_schemas[parsed["type"]], registry=registry,
                                format_checker=checker).iter_errors(parsed))
                            if artifact_errors:
                                errors.append(f"artifact schema mismatch: {artifact['path']}: {artifact_errors[0].message}")
        if not matching_declaration:
            errors.append("embedded parameter declaration has no matching digest-verified JSON artifact")
        manifest_id = package.get("integrity", {}).get("manifest") if isinstance(package.get("integrity"), dict) else None
        manifest_bytes = verified.get(manifest_id) if isinstance(manifest_id, str) else None
        if manifest_bytes is None:
            errors.append("integrity manifest is missing or not digest-verified JSON")
        else:
            try:
                manifest = parse_json(manifest_bytes)
                expected_artifacts = {a["id"]: a["sha256"] for a in package["artifacts"]
                                      if isinstance(a, dict) and a.get("id") != manifest_id
                                      and isinstance(a.get("id"), str) and isinstance(a.get("sha256"), str)}
                if (not isinstance(manifest, dict) or set(manifest) != {"packageId", "frameworkId", "frameworkVersion", "artifacts"}
                        or manifest["packageId"] != package.get("id")
                        or manifest["frameworkId"] != package.get("frameworkId")
                        or manifest["frameworkVersion"] != package.get("frameworkVersion")
                        or not isinstance(manifest["artifacts"], list)
                        or any(not isinstance(a, dict) or set(a) != {"id", "sha256"}
                               or not isinstance(a["id"], str) or not isinstance(a["sha256"], str)
                               for a in manifest["artifacts"])
                        or len(manifest["artifacts"]) != len(expected_artifacts)
                        or {a["id"]: a["sha256"] for a in manifest["artifacts"]} != expected_artifacts):
                    errors.append("integrity manifest does not match package artifacts and framework")
            except (ValueError, TypeError, KeyError, UnicodeDecodeError):
                errors.append("integrity manifest invalid")
        if isinstance(claims, list):
            for entry in claims:
                if (not isinstance(entry, dict) or not isinstance(entry.get("profile"), str)
                        or entry["profile"] not in MANIFESTS):
                    continue
                if not isinstance(entry.get("claimArtifactId"), str):
                    continue  # Already rejected by the package schema.
                content = verified.get(entry.get("claimArtifactId"))
                if content is None:
                    errors.append("profile claim artifact is missing or not digest-verified JSON")
                    continue
                try:
                    bundle = parse_json(content)
                    claim = bundle["claim"]
                    if (not isinstance(claim, dict) or not isinstance(claim.get("profiles"), list)
                            or entry["profile"] not in claim["profiles"]
                            or claim.get("governingFramework") != package.get("frameworkId")):
                        errors.append("profile claim subject or profile mismatch")
                        continue
                    if (not valid_profiles or not all(isinstance(p, str) for p in claim["profiles"])
                            or set(claim["profiles"]) - (set(profiles) - {FOUNDATION})):
                        errors.append("profile claim contains unlisted profile")
                        continue
                    if at is None:
                        errors.append("profile claim assessment time required")
                        continue
                    errors.extend(inspect_claim(claim, bundle["dependencies"], at))
                except (ValueError, KeyError, TypeError, AttributeError):
                    errors.append("profile claim bundle invalid")
    elif valid_profiles and set(profiles) - {FOUNDATION}:
        errors.append("profile claim artifacts require a package directory")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path)
    parser.add_argument("--at", help="RFC 3339 assessment time for linked candidate claims")
    args = parser.parse_args()
    try:
        package = parse_json(args.package.read_text())
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    try:
        at = instant(args.at) if args.at is not None else None
    except ValueError as exc:
        parser.error(str(exc))
    errors = check(package, args.package.parent, at)
    print(json.dumps({"structurallyConsistent": not errors,
                      "assessmentState": "author-side-structure-only", "errors": errors}, indent=2))
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()
