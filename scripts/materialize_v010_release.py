#!/usr/bin/env python3
"""Build versioned v0.10 publication sources from the reviewed Candidate inputs."""
import argparse
import json
import tempfile
from pathlib import Path

from stage_v010_schemas import ROOT, stage

BASE = ROOT / "candidate/v0.10.0"


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"expected exactly one publication marker: {old}")
    return source.replace(old, new)


def specification():
    source = (BASE / "specification.md").read_text(encoding="utf-8")
    replacements = {
        "permalink: /candidate/v0.10.0/specification/": "permalink: /specification/gaam-v0.10.0/",
        'artifact_type: "Proposed normative draft"': 'artifact_type: "Normative specification"',
        'normative_status: "Incomplete candidate draft; not the current edition"': 'normative_status: "Normative"',
        "**Proposed edition:** 0.10.0": "**Version:** 0.10.0",
        "**Status:** Incomplete normative draft; no v0.10.0 claim is valid yet": "**Status:** Candidate Specification",
        "**Source:** Frozen edition 0.9.0": "**Previous edition:** 0.9.0",
        "The final v0.10.0 promotion decision will confirm the IPR disposition against the final text and contributors before publication.":
        "The promotion decision for this edition records the final-text and contributor disposition.",
        ("This is an incomplete proposed edition of the Governance, Authority and Assurance Metamodel (GAAM). "
         "It is not the current normative edition. New obligations below require versioned schemas, conformance vectors, "
         "traceability and publication review before a v0.10.0 claim can be made. The frozen 0.9.0 edition remains the "
         "only published normative baseline."):
        ("This is Candidate Specification edition 0.10.0 of the Governance, Authority and Assurance Metamodel (GAAM). "
         "It defines the versioned normative contract for claims explicitly made against this edition. "
         "Historical 0.9.0 claims retain their original interpretation."),
        "these proposed obligations": "these v0.10.0 obligations",
        "The [candidate parameter registry]": "The [versioned parameter registry]",
        "The [draft declaration schema]": "The [versioned declaration schema]",
        "embedded in the candidate package.": "embedded in the v0.10.0 package.",
        "The [candidate v0.10.0 outcome vocabulary]": "The [v0.10.0 outcome vocabulary]",
        "The candidate validator checks": "The v0.10.0 validator checks",
        "at candidate intake": "at v0.10.0 intake",
        "For a proposed v0.10.0 claim": "For a v0.10.0 claim",
        "machine-readable candidate record": "machine-readable v0.10.0 record",
        "## 18. Artifact precedence and candidate invariants": "## 18. Artifact precedence and cross-profile invariants",
        "Known historical examples and draft status are recorded": "Known historical examples and their disposition are recorded",
        "this candidate rule does not revise": "this rule does not revise",
        "The following candidate invariants": "The following invariants",
        "For the candidate package format": "For the v0.10.0 package format",
        "against its candidate schema": "against its v0.10.0 schema",
    }
    for old, new in replacements.items():
        source = replace_once(source, old, new)
    source = source.replace("](../../LICENSE)", "](../LICENSE)")
    source = source.replace("](schema-text-divergences.json)", "](../candidate/v0.10.0/schema-text-divergences.json)")
    if "Incomplete normative draft" in source or "/candidate/v0.10.0/schemas/" in source:
        raise ValueError("draft publication marker remains in normative source")
    return source.encode("utf-8")


def outputs():
    result = {"v0.10.0/specification.md": specification()}
    with tempfile.TemporaryDirectory(prefix="gaam-v010-materialize-") as temporary:
        staged = Path(temporary) / "schemas"
        stage(staged)
        for path in staged.iterdir():
            result[f"v0.10.0/schemas/{path.name}"] = path.read_bytes()
    for path in (BASE / "profiles").rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(BASE)
        if path.suffix == ".json":
            result[str(Path("v0.10.0") / relative)] = path.read_bytes()
        else:
            content = path.read_text(encoding="utf-8")
            content = replace_once(content, "/candidate/v0.10.0/profiles/", "/v0.10.0/profiles/")
            content = replace_once(content, 'normative_status: "Candidate, not yet published as current"',
                                   'normative_status: "Normative Candidate profile"')
            result[str(Path("v0.10.0") / relative)] = content.encode("utf-8")
    for path in (BASE / "vocabularies").glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("status") != "incomplete-candidate":
            raise ValueError(f"unexpected candidate vocabulary state: {path.name}")
        data["status"] = "candidate"
        result[f"v0.10.0/vocabularies/{path.name}"] = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="fresh directory for proposed versioned sources")
    parser.add_argument("--check", action="store_true", help="compare tracked versioned sources to Candidate inputs")
    args = parser.parse_args()
    if args.check == bool(args.output):
        parser.error("select exactly one of --output or --check")
    generated = outputs()
    if args.check:
        mismatches = [path for path, content in generated.items()
                      if not (ROOT / path).is_file() or (ROOT / path).read_bytes() != content]
        actual = {str(path.relative_to(ROOT)) for path in (ROOT / "v0.10.0").rglob("*") if path.is_file()}
        mismatches.extend(sorted(actual - generated.keys()))
        if mismatches:
            parser.error("versioned publication drift: " + ", ".join(mismatches))
    else:
        if args.output.exists():
            parser.error("output already exists")
        for path, content in generated.items():
            target = args.output / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
    print(f"v0.10.0 versioned source parity: {len(generated)} files")


if __name__ == "__main__":
    main()
