#!/usr/bin/env python3
"""Lock the proposed edition-0.10 schema ID transition without publishing it."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
OUT = BASE / "identifier-plan.json"
CANDIDATE = "https://qbfconsulting.digital/governance-authority-assurance-metamodel/candidate/v0.10.0/schemas/"
FINAL = "https://qbfconsulting.digital/governance-authority-assurance-metamodel/v0.10.0/schemas/"


def build():
    schema_files = sorted((BASE / "schemas").glob("*.schema.json"))
    if len(schema_files) != 16:
        raise ValueError("candidate schema family inventory changed")
    mappings = []
    for path in schema_files:
        schema = json.loads(path.read_text())
        if schema.get("$id") != CANDIDATE + path.name:
            raise ValueError(f"candidate identifier mismatch: {path.name}")
        mappings.append({"family": path.name.removesuffix(".schema.json"),
                         "candidateId": schema["$id"], "releaseId": FINAL + path.name})
    profiles = sorted(json.loads(p.read_text())["id"] for p in (BASE / "profiles/manifests").glob("*.json"))
    vocabularies = sorted(json.loads(p.read_text())["id"] for p in (BASE / "vocabularies").glob("*.json"))
    if len(profiles) != 8 or len(vocabularies) != 7:
        raise ValueError("candidate profile or vocabulary inventory changed")
    return {
        "edition": "0.10.0", "status": "candidate-publication-plan",
        "releaseSchemaBase": FINAL,
        "schemaMappings": mappings,
        "localProfileTokens": profiles,
        "localVocabularyTokens": vocabularies,
        "historicalResolverMap": "docs/schema-resolver-map.json",
        "rule": "Release schemas must contain their releaseId as $id and be served byte-for-byte at that URL. Candidate URLs are not normative aliases. Local gaam: tokens do not assert a registered URI or URN namespace. The frozen 0.9 IDs are unchanged.",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = json.dumps(build(), indent=2) + "\n"
    if args.check:
        if not OUT.exists() or OUT.read_text() != result:
            parser.error("candidate identifier plan differs from source artifacts")
    else:
        OUT.write_text(result)
    print("candidate identifier plan: 16 schema IDs, 8 profile tokens, 7 vocabulary tokens")


if __name__ == "__main__":
    main()
