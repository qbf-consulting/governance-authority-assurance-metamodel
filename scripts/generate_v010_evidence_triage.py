#!/usr/bin/env python3
"""Route candidate test-reference gaps without asserting conformance or severity."""
import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
SOURCE = BASE / "requirement-traceability.json"
OUTPUT = BASE / "evidence-triage.json"

ROUTES = {
    "structural-testable": "final-artifact-schema-and-document-content",
    "behavioural-testable": "raw-consumer-positive-negative-boundary",
    "mixed": "structural-plus-contextual-consumer-and-review",
}
FIRST_WAVE = {
    "parameter-and-effect-floor": {"GAAM-GF-030", "GAAM-EFF-003"},
    "time-and-replay": {"GAAM-TIME-001", "GAAM-TIME-002", "GAAM-TIME-003", "GAAM-TIME-004",
                        "GAAM-RUN-010", "GAAM-RUN-011"},
    "agent-data-and-state": {"GAAM-AGT-023", "GAAM-AGT-024", "GAAM-AGT-025", "GAAM-AGT-027"},
    "revocation": {"GAAM-DEL-015", "GAAM-LIFE-006"},
    "privacy-and-redress": {"GAAM-PRIV-003", "GAAM-PRIV-004", "GAAM-PRIV-005", "GAAM-RED-009"},
    "outcome-and-claim": {"GAAM-OUT-002", "GAAM-CONF-007"},
}


def build(catalogue):
    if catalogue.get("candidateEdition") != "0.10.0" or catalogue.get("status") != "mapping-and-reference-audit-only":
        raise ValueError("wrong candidate catalogue or evidence status")
    requirements = catalogue["requirements"]
    ids = [r["id"] for r in requirements]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate requirement ID")
    gaps = [r for r in requirements if r["gapIssue"] == 135]
    if len(gaps) != catalogue["testableWithoutExecutableReference"]:
        raise ValueError("gap count differs from catalogue")
    groups = {rid: group for group, members in FIRST_WAVE.items() for rid in members}
    if sum(map(len, FIRST_WAVE.values())) != len(groups) or not set(groups) <= {r["id"] for r in gaps}:
        raise ValueError("first review wave has duplicate or non-gap IDs")
    entries = []
    for row in gaps:
        route = ROUTES.get(row["testability"])
        if (route is None or row["associatedTestReferences"] or row["requirementSpecificallyVerified"]
                or row["evidenceState"] != "not-established"):
            raise ValueError("gap was reclassified or acquired evidence; reassess triage")
        group = groups.get(row["id"])
        entries.append({"id": row["id"], "section": row["section"], "profiles": row["profiles"],
                        "testability": row["testability"], "evidenceRoute": route,
                        "reviewWave": "first" if group else "unassessed",
                        "firstWaveReason": group,
                        "disposition": "unresolved", "requirementSpecificallyVerified": False})
    return {"edition": "0.10.0", "source": "candidate/v0.10.0/requirement-traceability.json",
            "trackingIssue": 135, "status": "author-side-routing-not-closure",
            "counts": {"total": len(entries), "byRoute": dict(sorted(Counter(x["evidenceRoute"] for x in entries).items())),
                       "firstReviewWave": len(groups), "materialityUnassessed": len(entries) - len(groups)},
            "limitations": ["A first review wave is a sequencing judgment, not a severity or release-blocker decision.",
                            "Unassessed does not mean low impact or deferred.",
                            "A test reference, when added, is not proof that the whole requirement is satisfied.",
                            "The other catalogue rows with reference-only evidence also remain unverified."],
            "gaps": entries}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = json.dumps(build(json.loads(SOURCE.read_text())), indent=2) + "\n"
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != content:
            parser.error("candidate evidence triage is stale")
    else:
        OUTPUT.write_text(content)
    print("candidate evidence triage: 129 unresolved gaps routed; no conformance asserted")


if __name__ == "__main__":
    main()
