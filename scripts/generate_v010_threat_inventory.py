#!/usr/bin/env python3
"""Index candidate threat examples without asserting mitigation or test coverage."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate" / "v0.10.0"
SOURCE = BASE / "specification.md"
OUTPUT = BASE / "threat-inventory.json"
SECTIONS = (
    ("graph-security", "GAAM-GRAPH-012", "---"),
    ("risk-analysis", "GAAM-RISK-005", "**GAAM-RISK-001:**"),
    ("security-considerations", "GAAM-SEC-003", "**GAAM-SEC-001:**"),
)


def build(specification):
    threats = []
    for section, requirement, end in SECTIONS:
        anchor = f"**{requirement}:**"
        if specification.count(anchor) != 1:
            raise ValueError(f"missing or repeated section anchor {anchor}")
        body = specification.split(anchor, 1)[1].split(end, 1)[0]
        bullets = [re.sub(r"[;.]+$", "", line[2:].strip())
                   for line in body.splitlines() if line.startswith("- ")]
        if not bullets or len(bullets) != len(set(bullets)):
            raise ValueError(f"empty or duplicate threat list: {section}")
        for label in bullets:
            threats.append({
                "id": f"GAAM-THR-{len(threats) + 8:03}",
                "sourceSection": section,
                "sourceLabel": label,
                "requirements": [requirement],
                "tests": [],
                "unresolvedGap": {
                    "rationale": "No requirement-specific executable threat exercise is established by this inventory.",
                    "owner": "GAAM maintainers",
                    "reviewBy": "v0.10.0 release decision",
                    "trackingIssue": 135,
                },
            })
    return {"version": "0.10.0", "status": "candidate-gap-inventory",
            "historicalRegister": "../../threat-model/threat-register.json",
            "limitations": "List membership and requirement association do not demonstrate control effectiveness.",
            "threats": threats}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = json.dumps(build(SOURCE.read_text()), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != content:
            raise SystemExit("candidate threat inventory is stale")
    else:
        OUTPUT.write_text(content)
    print(f"candidate threat inventory: {len(json.loads(content)['threats'])} listed classes; no threat-specific tests asserted")


if __name__ == "__main__":
    main()
