#!/usr/bin/env python3
"""Stage proposed v0.10.0 schema bytes without changing the current edition."""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
CANDIDATE = "https://qbfconsulting.digital/governance-authority-assurance-metamodel/candidate/v0.10.0/schemas/"
FINAL = "https://qbfconsulting.digital/governance-authority-assurance-metamodel/v0.10.0/schemas/"


def stage(output, base=BASE):
    output = Path(output).resolve()
    if output.exists():
        raise ValueError("output already exists; refusing to replace staged or published bytes")
    plan = json.loads((base / "identifier-plan.json").read_text())
    mappings = plan["schemaMappings"]
    files = sorted((base / "schemas").glob("*.schema.json"))
    if (plan["edition"] != "0.10.0" or plan["releaseSchemaBase"] != FINAL or len(mappings) != 16
            or {item["family"] + ".schema.json" for item in mappings} != {p.name for p in files}):
        raise ValueError("candidate schema inventory differs from identifier plan")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="gaam-v010-stage-", dir=output.parent) as temp:
        staged = Path(temp) / "schemas"
        staged.mkdir()
        digests = {}
        for item in mappings:
            name = item["family"] + ".schema.json"
            source = (base / "schemas" / name).read_bytes()
            schema = json.loads(source)
            if (schema.get("$id") != item["candidateId"] or item["candidateId"] != CANDIDATE + name
                    or item["releaseId"] != FINAL + name):
                raise ValueError("candidate or release identifier mismatch: " + name)
            old = item["candidateId"].encode()
            if source.count(old) != 1:
                raise ValueError("candidate identifier must occur exactly once: " + name)
            content = source.replace(old, item["releaseId"].encode())
            released = json.loads(content)
            Draft202012Validator.check_schema(released)
            for ref in _refs(released):
                if "/candidate/" in ref or (not ref.startswith("#") and
                                             ref.split("#", 1)[0] not in {p.name for p in files}):
                    raise ValueError("unresolved or candidate schema reference: " + ref)
            (staged / name).write_bytes(content)
            digests[name] = hashlib.sha256(content).hexdigest()
        staged.rename(output)
    return digests


def _refs(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "$ref":
                yield child
            else:
                yield from _refs(child)
    elif isinstance(value, list):
        for child in value:
            yield from _refs(child)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="new, separate directory for staged release schema bytes")
    args = parser.parse_args()
    try:
        digests = stage(args.output)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps({"edition": "0.10.0", "status": "local-preflight-only",
                      "sha256": digests}, indent=2))


if __name__ == "__main__":
    main()
