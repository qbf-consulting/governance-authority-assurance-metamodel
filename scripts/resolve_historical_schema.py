#!/usr/bin/env python3
"""Resolve one frozen 0.9 schema ID to locally pinned bytes; never dereference it."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def resolve(identifier, root=ROOT):
    catalog = json.loads((root / "schemas/catalog.json").read_text())
    mapping = json.loads((root / "docs/schema-resolver-map.json").read_text())
    if catalog["version"] != "0.9.0" or catalog["base"] != mapping["canonicalIdPrefix"]:
        raise ValueError("HISTORICAL_CATALOG_MISMATCH")
    matches = [row for row in catalog["schemas"] if row["id"] == identifier]
    if len(matches) != 1:
        raise ValueError("UNKNOWN_HISTORICAL_SCHEMA_ID")
    name = matches[0]["name"]
    if name != Path(name).name or identifier != catalog["base"] + name:
        raise ValueError("HISTORICAL_CATALOG_MISMATCH")
    # This pin set is edition-specific. The 0.9.5 distribution checksum was
    # generated from a mutable checkout and is not available in a new edition.
    pins = json.loads((root / "docs/historical-schema-pins-v0.9.0.json").read_text())
    pinned = [row["sha256"] for row in pins["files"] if row["path"] == "schemas/" + name]
    if pins["algorithm"] != "sha-256" or pins.get("edition") != "0.9.0" or len(pinned) != 1:
        raise ValueError("HISTORICAL_PIN_MISSING_OR_AMBIGUOUS")
    data = (root / "schemas" / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != pinned[0]:
        raise ValueError("HISTORICAL_SCHEMA_BYTES_CHANGED")
    if json.loads(data)["$id"] != identifier:
        raise ValueError("HISTORICAL_SCHEMA_ID_MISMATCH")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema_id", help="exact v0.9.0 catalogue $id")
    args = parser.parse_args()
    try:
        data = resolve(args.schema_id)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(str(error), file=sys.stderr)
        return 1
    sys.stdout.buffer.write(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
