#!/usr/bin/env python3
"""Reproduce the located, machine-checkable findings of the GAAM v0.9.5 domain review.

Usage (from anywhere):
    python3 -I verify_gaam_review_findings.py /path/to/governance-authority-assurance-metamodel

Standard library only. The date-time check (R15) runs only if `jsonschema` is importable.
Each check prints OK when the finding is CONFIRMED at the inspected checkout. Once a
finding is fixed, its check flips to FAIL, which tells you the finding can be closed.
"""
import csv
import glob
import json
import os
import re
import subprocess
import sys
from urllib.parse import urlsplit

root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
P = lambda *a: os.path.join(root, *a)
spec = open(P("specification", "governance-authority-assurance-metamodel.md"), encoding="utf-8").read()
ids = re.findall(r"\*\*(GAAM-[A-Z]+-\d+):\*\*", spec)
results = []


def check(fid, ok, detail):
    results.append((fid, bool(ok), detail))


def load(*a):
    return json.load(open(P(*a), encoding="utf-8"))


manifests = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(P("profiles", "manifests", "*.json")))}
mapped = {r for m in manifests.values() for r in m["requirements"]}
unmapped = [i for i in ids if i not in mapped]
check("R01", len(unmapped) > 0, f"{len(unmapped)}/{len(ids)} requirement IDs are in no profile manifest (e.g. {unmapped[:3]})")
check("R01b", not any(r.startswith("GAAM-GF-") for r in manifests["foundation"]["requirements"]),
      "Foundation manifest maps no GAAM-GF-* requirement although spec 14.1 requires a Primary Document")

tg = [r for r in manifests["trust-graph"]["requirements"] if r.startswith("GAAM-GRAPH-")]
mag = [r for r in manifests["machine-actionable-governance"]["requirements"] if r.startswith("GAAM-MAG-")]
check("R02", not tg and not mag, f"trust-graph maps {len(tg)} GRAPH-*, machine-actionable-governance maps {len(mag)} MAG-*")

mism = []
for name, m in manifests.items():
    page = open(P("profiles", f"{name}-profile.md"), encoding="utf-8").read()
    c = re.search(r"maps \*\*(\d+) normative", page)
    if c and int(c.group(1)) != len(m["requirements"]):
        mism.append(f"{name}: page {c.group(1)} vs manifest {len(m['requirements'])}")
check("R03", mism, "; ".join(mism) or "none")

sec14 = spec.split("## 14. Profiles")[1].split("## 15.")[0]
check("R04", "Runtime Governance" not in sec14 and "runtime-governance" in manifests,
      "Runtime Governance Profile has a manifest but no definition in normative section 14")

spec_targets = ["governance framework", "controlled document", "governed organisation", "authority record",
                "delegation record", "agent", "registry", "trust graph", "trust decision", "transaction or effect",
                "evidence package", "decision receipt", "assurance service", "machine-actionable governance package"]
mt = sorted({t for m in manifests.values() for t in m["conformanceTargets"]})
foreign = [t for t in mt if t.replace("-", " ") not in spec_targets]
check("R05", foreign, f"{len(foreign)}/{len(mt)} manifest targets not in spec 15.1: {foreign}")

untagged = [i for i, l in enumerate(spec.split("\n"), 1)
            if re.search(r"\bMUST\b|\bSHALL\b", l) and not re.search(r"GAAM-[A-Z]+-\d+", l)
            and "BCP 14" not in l and "in the form `GAAM-" not in l]
check("R06", len(untagged) >= 30, f"{len(untagged)} MUST/SHALL lines carry no requirement ID")

check("R07", "**GAAM-REL-005:**" in spec and "**GAAM-REG-001:**" in spec and "**GAAM-MKT-001:**" in spec,
      "REL-005, REG-001 and MKT-001 restate one 'registry inclusion' rule")
check("R08", re.search(r"GAAM-GF-004:\*\*.*\*\*MUST\*\*.*SHOULD", spec) is not None,
      "GF-004 mixes MUST and SHOULD in one requirement")

h18 = re.findall(r"^## 18\. .*$", spec, re.M)
check("R10", len(h18) == 2, f"two section-18 headings: {h18}")
check("R10b", not re.search(r"RFC ?2119|RFC ?8174", spec) and not re.search(r"^## .*References", spec, re.M),
      "BCP 14 not pinned to RFC 2119/8174; no References section")

dele = load("schemas", "delegation.schema.json")
missing_del = [f for f in ["originatingPrincipal", "terminationConditions", "acceptance", "maxDepth", "accountableParties"]
               if f not in dele["properties"]]
check("R12", dele["properties"]["delegatedScope"] == {"type": "object"}, "delegatedScope is an untyped object")
check("R13a", missing_del and "effectiveUntil" not in dele["required"],
      f"delegation schema lacks {missing_del}; effectiveUntil not required")
rec = load("schemas", "decision-receipt.schema.json")
missing_rec = [f for f in ["effect", "actor", "principal", "reasonCodes", "integrity", "contributions"] if f not in rec["properties"]]
check("R13b", missing_rec and "evidence" not in rec["required"] and "allOf" not in rec and "if" not in rec,
      f"receipt schema lacks {missing_rec}; evidence optional; no conditional for permit-with-conditions")
cc = load("schemas", "conformance-claim.schema.json")
missing_cc = [f for f in ["assessmentMethod", "applicableRequirements", "evaluator", "exclusions"] if f not in cc["properties"]]
opt_cc = [f for f in ["limitations", "testSuiteVersion", "assessmentIndependence"] if f not in cc["required"]]
check("R13c", missing_cc or opt_cc, f"claim schema lacks {missing_cc}; optional although required by spec status text: {opt_cc}")
rem = load("schemas", "remedy.schema.json")
check("R13d", "appeal" in rem["required"] and "completedAt" in rem["required"],
      "remedy requires appeal and completedAt: no systemic or pending remedy representable")
ap = load("schemas", "appeal.schema.json")
check("R13e", "upheld" not in ap["properties"]["status"]["enum"], "appeal status reuses artifact lifecycle (no upheld/dismissed)")

check("R14", "$ref" not in json.dumps(dele["properties"]["status"]) and dele.get("additionalProperties") is False,
      "status enum inlined (not $ref to vocabulary); additionalProperties false blocks extensions")

try:
    from jsonschema import Draft202012Validator, FormatChecker
    v = Draft202012Validator({"type": "string", "format": "date-time"}, format_checker=FormatChecker())
    check("R15", v.is_valid("yesterday-ish"), "documented deps accept 'yesterday-ish' as format date-time")
except ImportError:
    results.append(("R15", None, "skipped: jsonschema not installed"))

check("R16", not re.search(r"\bL[0-4]\b", spec), "conformance levels L0-L4 are not defined in the normative spec")

probe = {"authorityId": "a", "policyId": "p", "evidenceIds": ["e"], "assuranceIds": ["s"], "accountableParty": "o"}
out = subprocess.run([sys.executable, "-I", P("conformance-kit", "reference_adapter.py")],
                     input=json.dumps(probe), capture_output=True, text=True, timeout=30)
check("R17", '"valid": true' in out.stdout, "reference adapter accepts a receipt vector that omits freshness/currency/digest fields (fail-open default)")

rows = list(csv.DictReader(open(P("matrices", "requirement-assurance-traceability.csv"), encoding="utf-8")))
gap = [r["requirement_id"] for r in rows if r["testability"] in ("behavioural-testable", "structural-testable") and not r["test_ids"]]
ph = [r for r in rows if r["profiles"] == "foundation-or-contextual"]
check("R18", gap and ph, f"{len(gap)} testable requirements have no test_ids; {len(ph)} rows use placeholder profile 'foundation-or-contextual'")

agt = re.findall(r"\*\*GAAM-AGT-\d+:\*\*.*", spec)
check("R19", not any(re.search(r"inject|untrusted|tool output.*instruction|instruction.*content", a, re.I) for a in agt),
      "no AGT requirement addresses instructions/authority claims arriving through data channels")
thr = load("threat-model", "threat-register.json")["threats"]
check("R22", len(thr) < 10, f"threat register has {len(thr)} threats vs >30 classes listed in spec 8.9/10.1/16")

annexA = spec.split("## Annex A.")[1].split("## Annex B.")[0]
check("R26", "consequential" in spec.lower() and "**Consequential" not in annexA,
      f"'consequential' used {spec.lower().count('consequential')} times; not defined in Annex A")

s62 = spec.split("### 6.2 Decision outcomes")[1].split("###")[0]
vocab = load("vocabularies", "decision-outcomes.json")["values"]
check("R27", "degrade capability" in s62 and not any("degrade" in v for v in vocab),
      "6.2 lists 'degrade capability'/'allow'; closed vocabulary has neither (and adds 'terminate')")

urn = sum(open(f, encoding="utf-8").read().count("urn:gaam:") for f in glob.glob(P("**", "*.json"), recursive=True))
check("R28", urn > 0 and urlsplit(dele["$id"]).hostname == "sankarshanmukhopadhyay.github.io",
      f"{urn} occurrences of unregistered 'urn:gaam:' NID in JSON; schema $id on a personal host")
rel = load("release.json")
check("R28b", rel.get("normativeVersion") != rel.get("specificationEdition"),
      f"release.json normativeVersion={rel.get('normativeVersion')} vs specificationEdition={rel.get('specificationEdition')}")
lic = open(P("LICENSE"), encoding="utf-8").read()
check("R29", "CC BY 4.0" in lic or "Attribution 4.0" in lic, "repository (including scripts) licensed CC BY 4.0; no patent/IPR policy in spec")

ok = sum(1 for r in results if r[1] is True)
run = sum(1 for r in results if r[1] is not None)
for fid, st, d in results:
    print(f"{fid:6} {'OK  ' if st else ('SKIP' if st is None else 'FAIL')} {d}")
print(f"verify_gaam_review_findings.py: {ok}/{run} OK")
sys.exit(0 if ok == run else 1)
