#!/usr/bin/env python3
"""Check proposed v0.10 profile closure and retention of frozen source IDs."""
import json
import re
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
PROFILE_DIR = ROOT / "candidate" / "v0.10.0" / "profiles"
SOURCE = ROOT / "candidate" / "v0.10.0" / "specification.md"
FROZEN = ROOT / "specification" / "governance-authority-assurance-metamodel.md"
HOMES = {
    "trust-graph": {"GRAPH", "REL"},
    "machine-actionable-governance": {"MAG"},
    "continuous-assurance": {"OBS"},
    "agentic-systems": {"AGT"},
    "runtime-governance": {"RUN"},
}
FOUNDATION = {"GF", "EVID", "DEC", "EFF", "CTX", "EVT", "HARM",
              "RISK", "RED", "SEC", "PRIV", "RES", "PROF", "PCOMP", "TIME"}


def check_profiles(specification, manifests, pages, frozen=None):
    ids = re.findall(r"\*\*(GAAM-[A-Z]+-\d+):\*\*", specification)
    errors = []
    if len(ids) != len(set(ids)):
        errors.append("duplicate normative requirement identifier")
    expected_ids = set(ids)
    if frozen is not None:
        historic = set(re.findall(r"\*\*(GAAM-[A-Z]+-\d+):\*\*", frozen))
        if len(historic) != 190 or not historic <= expected_ids:
            errors.append(f"candidate removed frozen requirement IDs {sorted(historic - expected_ids)}")
    mapped = set()
    names = set(manifests)
    profile_ids = {m.get("id") for m in manifests.values()}
    if len(profile_ids) != len(names):
        errors.append("duplicate profile identifier")
    if names != {"foundation", "trust-graph", "machine-actionable-governance",
                 "continuous-assurance", "runtime-governance", "delegated-authority",
                 "agentic-systems", "high-impact-systems"}:
        errors.append("candidate profile set differs from the eight published families")
    for slug, manifest in manifests.items():
        prefix = f"gaam:profile:{slug}:0.10.0"
        if manifest.get("id") != prefix or manifest.get("version") != "0.10.0":
            errors.append(f"{slug}: identifier/version mismatch")
        requirements = manifest.get("requirements", [])
        if len(requirements) != len(set(requirements)):
            errors.append(f"{slug}: duplicate requirement")
        mapped.update(requirements)
        unknown = set(requirements) - expected_ids
        if unknown:
            errors.append(f"{slug}: unknown requirements {sorted(unknown)}")
        for dependency in manifest.get("dependencies", []):
            if dependency not in profile_ids:
                errors.append(f"{slug}: missing dependency {dependency}")
        if slug != "foundation" and "gaam:profile:foundation:0.10.0" not in manifest.get("dependencies", []):
            errors.append(f"{slug}: missing Foundation dependency")
        page = pages.get(slug, "")
        if f"**Version:** 0.10.0" not in page or f"**{len(requirements)} normative requirements**" not in page:
            errors.append(f"{slug}: page version or count differs from manifest")
    for slug, families in {**HOMES, "foundation": FOUNDATION}.items():
        required = {rid for rid in ids if rid.split("-")[1] in families}
        missing = required - set(manifests.get(slug, {}).get("requirements", []))
        if missing:
            errors.append(f"{slug}: missing home requirements {sorted(missing)}")
    if set(manifests.get("foundation", {}).get("conformanceTargets", [])) != {"framework"}:
        errors.append("Foundation target must be the framework; documents are assessed within it")
    unmapped = expected_ids - mapped
    if unmapped:
        errors.append(f"unprofiled normative requirements {sorted(unmapped)}")
    return errors


def main():
    manifests = {p.stem: json.loads(p.read_text()) for p in (PROFILE_DIR / "manifests").glob("*.json")}
    pages = {p.name.removesuffix("-profile.md"): p.read_text()
             for p in PROFILE_DIR.glob("*-profile.md")}
    ids = re.findall(r"\*\*(GAAM-[A-Z]+-\d+):\*\*", SOURCE.read_text())
    errors = check_profiles(SOURCE.read_text(), manifests, pages, FROZEN.read_text())
    # The v0.9 schema is a structural check only; v0.10 semantics live in the
    # candidate validator until a versioned schema and specification are ready.
    schema = json.loads((ROOT / "schemas" / "profile-manifest.schema.json").read_text())
    validator = Draft202012Validator(schema)
    for slug, manifest in manifests.items():
        errors.extend(f"{slug}: schema: {error.message}" for error in validator.iter_errors(manifest))
    if errors:
        for error in errors:
            print(error)
        raise SystemExit(1)
    print(f"v0.10 profile candidate: PASS ({len(manifests)} profiles, {len(ids)}/{len(ids)} draft IDs mapped; 190 frozen IDs retained)")


if __name__ == "__main__":
    main()
