#!/usr/bin/env python3
"""Structural candidate package intake; does not authenticate integrity or authority."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from validate_parameters import assess

BASE = Path(__file__).resolve().parent


def parse_json(content):
    def reject_constant(value):
        raise ValueError(f"non-finite JSON number: {value}")

    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(content, object_pairs_hook=unique_keys,
                      parse_constant=reject_constant)


def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def check(package, package_dir=None):
    schema = json.loads((BASE / "schemas/gaam-package.schema.json").read_text())
    parameter_schema = json.loads((BASE / "schemas/declared-parameters.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    registry = Registry().with_resource(parameter_schema["$id"], Resource.from_contents(parameter_schema))
    checker = FormatChecker()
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
    declarations = package.get("parameterDeclarations")
    if isinstance(declarations, dict):
        errors.extend(assess(declarations))
        if declarations.get("frameworkId") != package.get("frameworkId"):
            errors.append("parameter declaration framework mismatch")
    artifacts = package.get("artifacts")
    if isinstance(artifacts, list):
        for key in ("id", "path"):
            values = [item.get(key) for item in artifacts
                      if isinstance(item, dict) and isinstance(item.get(key), str)]
            if len(values) != len(set(values)):
                errors.append(f"duplicate artifact {key}")
    if package_dir is not None and isinstance(package.get("artifacts"), list):
        root = package_dir.resolve()
        matching_declaration = False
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
                    try:
                        matching_declaration |= canonical_json(parse_json(content)) == canonical_json(declarations)
                    except (UnicodeDecodeError, ValueError):
                        pass
        if not matching_declaration:
            errors.append("embedded parameter declaration has no matching digest-verified JSON artifact")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    try:
        package = parse_json(args.package.read_text())
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    errors = check(package, args.package.parent)
    print(json.dumps({"structurallyConsistent": not errors,
                      "assessmentState": "author-side-structure-only", "errors": errors}, indent=2))
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()
