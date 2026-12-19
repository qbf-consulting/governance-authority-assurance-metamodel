#!/usr/bin/env python3
"""Candidate-only structural parameter intake; does not establish a compliant threshold."""
import argparse
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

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


def assess(data):
    schema = json.loads((BASE / "schemas/declared-parameters.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    errors = [error.message for error in Draft202012Validator(schema).iter_errors(data)]
    if not isinstance(data, dict):
        return errors
    classes = data.get("effectClasses", [])
    if not isinstance(classes, list):
        return errors
    names = [item.get("id") for item in classes if isinstance(item, dict)]
    if len(names) != len(set(names)):
        errors.append("duplicate effect class")
    ids = set(re.findall(r"\*\*(GAAM-[A-Z]+-\d+):\*\*", (BASE / "specification.md").read_text()))
    for item in classes:
        if isinstance(item, dict) and isinstance(item.get("requirementParameters"), dict):
            for rid in item["requirementParameters"]:
                if rid not in ids:
                    errors.append(f"unknown candidate requirement: {rid}")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("declaration", type=Path)
    args = parser.parse_args()
    try:
        data = parse_json(args.declaration.read_text())
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    errors = assess(data)
    print(json.dumps({"structurallyConsistent": not errors,
                      "assessmentState": "author-side-structure-only",
                      "errors": errors}, indent=2))
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()
