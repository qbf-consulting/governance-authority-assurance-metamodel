#!/usr/bin/env python3
"""Build a candidate requirement index without turning references into assurance."""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate" / "v0.10.0"
SOURCE = BASE / "specification.md"
FROZEN = ROOT / "matrices" / "requirement-assurance-traceability.csv"
OUTPUT = BASE / "requirement-traceability.json"
NEW_TESTABILITY = {
    "GAAM-EFF-003": "mixed",
    "GAAM-GF-025": "structural-testable",
    "GAAM-GF-030": "mixed",
    "GAAM-RED-010": "mixed",
    "GAAM-RED-009": "mixed",
    "GAAM-AGT-027": "behavioural-testable",
    "GAAM-PRIV-003": "mixed", "GAAM-PRIV-004": "mixed", "GAAM-PRIV-005": "mixed",
    "GAAM-DEL-015": "behavioural-testable", "GAAM-LIFE-006": "behavioural-testable",
    **{f"GAAM-CDOC-{n:03}": "structural-testable" for n in range(1, 21)},
    **{f"GAAM-INV-{n:03}": "mixed" for n in range(1, 9)},
    "GAAM-GRAPH-010": "mixed", "GAAM-RISK-004": "structural-testable",
    "GAAM-DIV-001": "mixed",
    **{rid: "mixed" for rid in ['GAAM-CORE-006', 'GAAM-CORE-007', 'GAAM-EVID-005', 'GAAM-DEC-005', 'GAAM-REL-007', 'GAAM-REL-008', 'GAAM-REL-009', 'GAAM-DEL-014', 'GAAM-AUTH-009', 'GAAM-RUN-012', 'GAAM-RUN-013', 'GAAM-GRAPH-011', 'GAAM-GRAPH-012', 'GAAM-ASSUR-012', 'GAAM-ASSUR-013', 'GAAM-RISK-005', 'GAAM-SAFE-004', 'GAAM-MAG-006', 'GAAM-CONF-010', 'GAAM-SEC-003', 'GAAM-RUN-014']},
    **{f"GAAM-GF-{n:03}": "structural-testable" for n in list(range(13, 25)) + list(range(26, 30))},
    **{f"GAAM-TIME-{n:03}": "behavioural-testable" for n in range(1, 5)},
    "GAAM-RUN-010": "behavioural-testable", "GAAM-RUN-011": "behavioural-testable",
    **{f"GAAM-AGT-{n:03}": "mixed" for n in range(23, 26)},
    "GAAM-CONF-007": "structural-testable",
    "GAAM-CONF-008": "mixed", "GAAM-CONF-009": "mixed",
}
TESTABLE = {"behavioural-testable", "structural-testable", "mixed"}


def requirements(spec):
    section = "document-status"
    found = []
    collecting = False
    for line in spec.splitlines():
        if re.match(r"^#{2,3} ", line):
            section = line.lstrip("# ")
        match = re.match(r"^\*\*(GAAM-[A-Z]+-\d+):\*\* (.+)", line)
        if match:
            found.append((match.group(1), section, match.group(2)))
            collecting = match.group(2).endswith(":")
        elif collecting and line.startswith("- "):
            rid, heading, wording = found[-1]
            found[-1] = (rid, heading, wording + " " + line[2:].strip())
        elif line.strip():
            collecting = False
    if len(found) != len({x[0] for x in found}):
        raise ValueError("duplicate candidate requirement ID")
    return found


def build(spec, frozen_rows, manifests):
    rows = requirements(spec)
    prior = {r["requirement_id"]: r for r in frozen_rows}
    if len(prior) != len(frozen_rows) or len(prior) != 190:
        raise ValueError("frozen matrix ID set changed")
    ids = {rid for rid, _, _ in rows}
    if not set(prior) <= ids:
        raise ValueError("candidate removed frozen IDs")
    if ids - set(prior) != set(NEW_TESTABILITY):
        raise ValueError(f"undispositioned candidate IDs: {sorted((ids - set(prior)) ^ set(NEW_TESTABILITY))}")
    mapped = {}
    for slug, manifest in manifests.items():
        for rid in manifest["requirements"]:
            mapped.setdefault(rid, set()).add(slug)
    if ids != set(mapped):
        raise ValueError("candidate profile mapping differs from normative IDs")
    result = []
    for rid, section, wording in rows:
        earlier = prior.get(rid)
        testability = earlier["testability"] if earlier else NEW_TESTABILITY[rid]
        refs = [x for x in earlier["test_ids"].split(";") if x] if earlier else []
        non_test = [x for x in refs if x == "claim-level-evidence"]
        executable_refs = [x for x in refs if x not in non_test]
        gap = testability in TESTABLE and not executable_refs
        result.append({
            "id": rid, "section": section, "wording": wording,
            "profiles": sorted(mapped[rid]), "testability": testability,
            "associatedTestReferences": executable_refs,
            "nonTestPlaceholders": non_test,
            "requirementSpecificallyVerified": False,
            "evidenceState": "reference-only" if executable_refs else "not-established",
            "gapIssue": 135 if gap else None,
        })
    return {
        "candidateEdition": "0.10.0", "sourceEdition": "0.9.0",
        "status": "mapping-and-reference-audit-only",
        "requirements": result,
        "counts": dict(sorted(Counter(r["evidenceState"] for r in result).items())),
        "testableWithoutExecutableReference": sum(r["gapIssue"] is not None for r in result),
        "limitations": [
            "Fixture links are associations, not requirement-specific executable assertions.",
            "Candidate schema and scope tests do not establish independent implementation or runtime authorization.",
            "Human governance and operational evidence require separate assessment."
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with FROZEN.open(newline="", encoding="utf-8") as file:
        prior = list(csv.DictReader(file))
    manifests = {p.stem: json.loads(p.read_text()) for p in (BASE / "profiles" / "manifests").glob("*.json")}
    data = json.dumps(build(SOURCE.read_text(), prior, manifests), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != data:
            raise SystemExit("candidate traceability catalogue is stale")
    else:
        OUTPUT.write_text(data)
    result = json.loads(data)
    print(f"candidate traceability: {len(result['requirements'])} IDs; {result['testableWithoutExecutableReference']} testable reference gaps; no requirement-specific verification asserted")


if __name__ == "__main__":
    main()
