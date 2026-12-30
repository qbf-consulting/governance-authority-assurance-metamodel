#!/usr/bin/env python3
"""Publish each edition's schema bytes at its own Pages path after Jekyll build."""
from pathlib import Path
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"


def main() -> int:
    release = json.loads((ROOT / "release.json").read_text())
    version = release["version"]
    canonical_version = release.get("canonicalArtifactVersion", release.get("semanticBaseline", release["normativeVersion"]))
    schema_base = release["schemaBase"]
    publication_base = release.get("publicationBase", schema_base)
    version_path = f"v{canonical_version}"

    if not publication_base.rstrip("/").endswith(f"/{version_path}/schemas"):
        print(f"error: publicationBase does not match canonical artifact version path {version_path}: {publication_base}", file=sys.stderr)
        return 1

    if not SITE.is_dir():
        print(f"error: {SITE} does not exist; run jekyll build first", file=sys.stderr)
        return 1

    historical = sorted((ROOT / "schemas").glob("*.schema.json"))
    if not historical:
        print("error: no schema files found under schemas/", file=sys.stderr)
        return 1

    historical_base = json.loads((ROOT / "docs/schema-resolver-map.json").read_text())["canonicalIdPrefix"]
    for src in historical:
        data = json.loads(src.read_text())
        sid = data.get("$id", "")
        if sid != historical_base + src.name:
            print(f"error: historical {src.name} $id mismatch: {sid}", file=sys.stderr)
            return 1
    edition_sources = [("v0.9.0", historical)]
    if canonical_version == "0.10.0":
        current = sorted((ROOT / "v0.10.0/schemas").glob("*.schema.json"))
        if len(current) != 16:
            print("error: expected sixteen v0.10.0 release schemas", file=sys.stderr)
            return 1
        for src in current:
            sid = json.loads(src.read_text()).get("$id")
            if sid != schema_base + src.name:
                print(f"error: v0.10.0 {src.name} $id mismatch: {sid}", file=sys.stderr)
                return 1
        edition_sources.append((version_path, current))
    else:
        if schema_base != historical_base:
            print("error: historical release schemaBase mismatch", file=sys.stderr)
            return 1

    for path, sources in edition_sources:
        dest = SITE / path / "schemas"
        dest.mkdir(parents=True, exist_ok=True)
        for src in sources:
            shutil.copy2(src, dest / src.name)

    print(
        f"Mirrored {', '.join(f'{len(sources)} {path}' for path, sources in edition_sources)} schemas "
        f"(release {version}; publication base {publication_base})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
