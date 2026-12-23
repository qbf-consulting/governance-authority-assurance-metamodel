#!/usr/bin/env python3
"""Generate exact candidate ID/profile crosswalk without asserting conformance."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "candidate/v0.10.0/requirement-migration.json"


def manifests(directory):
    result = {}
    for path in sorted(directory.glob("*.json")):
        manifest = json.loads(path.read_text())
        for rid in manifest["requirements"]:
            result.setdefault(rid, []).append(path.stem)
    return result


def build():
    frozen = ROOT / "specification/governance-authority-assurance-metamodel.md"
    source_wording = dict(re.findall(r"^\*\*(GAAM-[A-Z]+-\d+):\*\*\s*(.*)$", frozen.read_text(), re.M))
    old_ids = set(source_wording)
    old_profiles = manifests(ROOT / "profiles/manifests")
    new_profiles = manifests(ROOT / "candidate/v0.10.0/profiles/manifests")
    trace = json.loads((ROOT / "candidate/v0.10.0/requirement-traceability.json").read_text())
    new_ids = {row["id"] for row in trace["requirements"]}
    candidate_wording = {row["id"]: row["wording"] for row in trace["requirements"]}
    if len(old_ids) != 190 or len(new_ids) != 281 or not old_ids <= new_ids or set(new_profiles) != new_ids:
        raise ValueError("source ID set, candidate ID set or candidate profile coverage changed")
    if not set(old_profiles) <= old_ids:
        raise ValueError("historical manifest contains an unknown source ID")
    return {
        "sourceEdition": "0.9.0",
        "candidateEdition": "0.10.0",
        "status": "candidate-identifier-and-profile-crosswalk",
        "rule": "A retained ID is not an unchanged profile obligation or transferable claim. wordingChanged compares the exact requirement paragraphs, not semantic equivalence; reassess wording, context, evidence and dependencies. Candidate IDs are not claimable until promotion.",
        "counts": {"retained": len(old_ids), "added": len(new_ids - old_ids), "removed": len(old_ids - new_ids),
                   "retainedWordingChanged": sum(source_wording[rid] != candidate_wording[rid] for rid in old_ids)},
        "requirements": [
            {"id": rid, "mapping": "retained" if rid in old_ids else "added",
             "sourceProfiles": old_profiles.get(rid, []), "candidateProfiles": new_profiles[rid],
             **({"wordingChanged": True, "sourceWording": source_wording[rid]}
                if rid in old_ids and source_wording[rid] != candidate_wording[rid] else {})}
            for rid in sorted(new_ids)
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    generated = json.dumps(build(), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if not OUT.exists() or OUT.read_text() != generated:
            parser.error("requirement migration crosswalk differs from current sources")
    else:
        OUT.write_text(generated)
    print("candidate requirement migration: 190 retained, 91 added, 0 removed; retained wording changes recorded")


if __name__ == "__main__":
    main()
