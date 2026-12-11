#!/usr/bin/env python3
"""Structural candidate package intake; does not authenticate integrity or authority."""
import argparse
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from validate_parameters import assess

BASE = Path(__file__).resolve().parent


def check(package, package_dir=None):
    schema = json.loads((BASE / "schemas/gaam-package.schema.json").read_text())
    parameter_schema = json.loads((BASE / "schemas/declared-parameters.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    registry = Registry().with_resource(parameter_schema["$id"], Resource.from_contents(parameter_schema))
    errors = [error.message for error in Draft202012Validator(schema, registry=registry).iter_errors(package)]
    if not isinstance(package, dict):
        return errors
    declarations = package.get("parameterDeclarations")
    if isinstance(declarations, dict):
        errors.extend(assess(declarations))
        if declarations.get("frameworkId") != package.get("frameworkId"):
            errors.append("parameter declaration framework mismatch")
    if package_dir is not None and isinstance(package.get("artifacts"), list):
        root = package_dir.resolve()
        for artifact in package["artifacts"]:
            if not isinstance(artifact, dict) or not isinstance(artifact.get("path"), str):
                continue
            path = root / artifact["path"]
            if not path.resolve().is_relative_to(root) or not path.is_file():
                errors.append(f"missing or escaping artifact: {artifact['path']}")
            elif isinstance(artifact.get("sha256"), str):
                if hashlib.sha256(path.read_bytes()).hexdigest() != artifact["sha256"]:
                    errors.append(f"artifact digest mismatch: {artifact['path']}")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    try:
        package = json.loads(args.package.read_text())
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    errors = check(package, args.package.parent)
    print(json.dumps({"structurallyConsistent": not errors,
                      "assessmentState": "author-side-structure-only", "errors": errors}, indent=2))
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()
