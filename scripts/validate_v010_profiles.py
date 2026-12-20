#!/usr/bin/env python3
"""Check proposed v0.10 profile closure and retention of frozen source IDs."""
import json
import re
import subprocess
import sys
from pathlib import Path
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

ROOT = Path(__file__).resolve().parents[1]
PROFILE_DIR = ROOT / "candidate" / "v0.10.0" / "profiles"
SOURCE = ROOT / "candidate" / "v0.10.0" / "specification.md"
FROZEN = ROOT / "specification" / "governance-authority-assurance-metamodel.md"
TARGETS = ROOT / "candidate" / "v0.10.0" / "vocabularies" / "conformance-targets.json"
SCHEMA_BASE = ROOT / "candidate" / "v0.10.0" / "schemas"
OUTCOMES = ROOT / "candidate" / "v0.10.0" / "vocabularies" / "decision-outcomes.json"
LIFECYCLE = ROOT / "candidate" / "v0.10.0" / "vocabularies" / "lifecycle-states.json"
VOCABULARIES = ROOT / "candidate" / "v0.10.0" / "vocabularies"
EXTENSION_KEY_PATTERN = r"^https?://[^\s/?#]+(?:/[^\s#]*)?$"
HOMES = {
    "trust-graph": {"GRAPH", "REL"},
    "machine-actionable-governance": {"MAG"},
    "continuous-assurance": {"OBS"},
    "agentic-systems": {"AGT"},
    "runtime-governance": {"RUN"},
}
FOUNDATION = {"GF", "EVID", "DEC", "EFF", "CTX", "EVT", "HARM",
              "CORE", "RISK", "CDOC", "INV", "DIV", "RED", "SEC", "PRIV", "RES", "PROF", "PCOMP", "TIME"}


def check_schema_set(candidate, frozen_names):
    """Check the versioned artifact family and extension boundary, not semantic parity."""
    errors = []
    expected = frozen_names | {"declared-parameters", "evidence-manifest", "implementation-report"}
    if set(candidate) != expected:
        errors.append(f"candidate schema family mismatch: {sorted(set(candidate) ^ expected)}")
    for name, schema in candidate.items():
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError as exc:
            errors.append(f"{name}: invalid JSON Schema: {exc}")
            continue
        expected_id = f"https://qbfconsulting.digital/governance-authority-assurance-metamodel/candidate/v0.10.0/schemas/{name}.schema.json"
        if schema.get("$id") != expected_id:
            errors.append(f"{name}: candidate $id mismatch")
        if schema.get("additionalProperties") is not False:
            errors.append(f"{name}: open core properties")
        extension = schema.get("properties", {}).get("extensions")
        if extension is not None and (extension.get("type") != "object"
                                      or extension.get("propertyNames", {}).get("pattern") != EXTENSION_KEY_PATTERN):
            errors.append(f"{name}: extension key contract mismatch")
    return errors


def check_structure(specification):
    sections = re.findall(r"^## (\d+)\. ", specification, re.MULTILINE)
    errors = []
    if sections != [str(n) for n in range(1, 20)]:
        errors.append("numbered specification sections are missing, repeated or out of order")
    normative_body = specification.split("## 2. Core metamodel", 1)[-1]
    for number, line in enumerate(normative_body.splitlines(), 1):
        if re.search(r"\b(?:MUST|MUST NOT|SHALL|SHALL NOT|SHOULD|SHOULD NOT|MAY)\b", line):
            if not re.match(r"^\*\*GAAM-[A-Z]+-\d+:\*\*", line):
                errors.append(f"UNTAGGED-NORMATIVE: body line {number}")
    if "## Annex A." not in specification:
        errors.append("missing first annex")
    elif re.search(r"\*\*GAAM-[A-Z]+-\d+:\*\*", specification.split("## Annex A.", 1)[1]):
        errors.append("normative requirement appears after informative annexes")
    return errors


def check_outcomes(specification, receipt_schema, vocabulary):
    """Guard the candidate outcome terms across text, schema and vocabulary."""
    errors = []
    declaration = re.search(
        r"\*\*GAAM-OUT-002:\*\* The base outcome vocabulary \*\*MUST\*\* support ([^.]+)\.",
        specification)
    section = re.search(r"The base outcome tokens are (.+?) \(GAAM-OUT-002\)\.", specification)
    if not declaration or not section:
        return ["candidate outcome vocabulary text missing"]
    normative = [token for token in re.findall(r"[a-z]+(?:-[a-z]+)*", declaration.group(1))
                 if token != "and"]
    described = re.findall(r"`([^`]+)`", section.group(1))
    values = vocabulary.get("values", [])
    if (vocabulary.get("id") != "gaam:decision-outcomes:0.10.0"
            or vocabulary.get("version") != "0.10.0"
            or vocabulary.get("extensionPolicy") != "closed-until-governed-registration"
            or len(values) != len(set(values))):
        errors.append("candidate decision outcome vocabulary identity or uniqueness mismatch")
    if normative != values or described != values:
        errors.append("candidate decision outcome text/vocabulary mismatch")
    if receipt_schema.get("properties", {}).get("outcome", {}).get("enum") != values:
        errors.append("candidate receipt outcome/vocabulary mismatch")
    return errors


def check_lifecycle(schemas, candidate, frozen):
    """Guard generic state parity without inferring authorized transitions."""
    errors = []
    values = candidate.get("values", [])
    if (candidate.get("id") != "gaam:lifecycle-states:0.10.0"
            or candidate.get("version") != "0.10.0"
            or candidate.get("extensionPolicy") != "closed-until-governed-registration"
            or not values or len(values) != len(set(values))):
        errors.append("candidate lifecycle vocabulary identity or uniqueness mismatch")
    if values != frozen.get("values", []):
        errors.append("candidate generic lifecycle states differ from frozen baseline")
    for name in ("agent-governance-identity", "evidence", "delegation", "authority", "assurance"):
        if schemas[name]["properties"]["status"].get("enum") != values:
            errors.append(f"{name}: generic lifecycle status/vocabulary mismatch")
    generic = [branch["then"]["properties"] for branch in schemas["governance-event"]["allOf"]
               if branch.get("if", {}).get("properties", {}).get("artifactKind", {}).get("const") == "generic"]
    if (len(generic) != 1 or generic[0].get("priorState", {}).get("enum") != [None, *values]
            or generic[0].get("newState", {}).get("enum") != values):
        errors.append("governance-event: generic state/vocabulary mismatch")
    return errors


def check_event_domains(schemas, vocabularies):
    """Check candidate redress and event token copies, not transition authority."""
    errors = []
    for name in ("governance-event-types", "appeal-states", "remedy-states"):
        vocabulary = vocabularies[name]
        values = vocabulary.get("values", [])
        if (vocabulary.get("id") != f"gaam:{name}:0.10.0"
                or vocabulary.get("version") != "0.10.0" or not values
                or len(values) != len(set(values))):
            errors.append(f"{name}: candidate vocabulary identity or uniqueness mismatch")
    if schemas["governance-event"]["properties"]["eventType"].get("enum") != vocabularies["governance-event-types"].get("values"):
        errors.append("governance-event: event type/vocabulary mismatch")
    for kind in ("appeal", "remedy"):
        values = vocabularies[f"{kind}-states"].get("values", [])
        if schemas[kind]["properties"]["status"].get("enum") != values:
            errors.append(f"{kind}: status/vocabulary mismatch")
        branches = [b["then"]["properties"] for b in schemas["governance-event"]["allOf"]
                    if b.get("if", {}).get("properties", {}).get("artifactKind", {}).get("const") == kind]
        if (len(branches) != 1 or branches[0].get("priorState", {}).get("enum") != [None, *values]
                or branches[0].get("newState", {}).get("enum") != values):
            errors.append(f"governance-event: {kind} state/vocabulary mismatch")
    return errors


def check_delegation_end(specification, schema):
    """Guard the candidate DEL-001 end alternative across text and schema."""
    errors = []
    line = next((line for line in specification.splitlines()
                 if line.startswith("**GAAM-DEL-001:**")), "")
    if ("effective start, together with an explicit effective end or one or more termination conditions" not in line
            or "the first to occur ends operative authority" not in line
            or "unevaluated condition is not evidence of continuing authority" not in line):
        errors.append("GAAM-DEL-001: candidate end rule text mismatch")
    alternatives = schema.get("anyOf", [])
    required = schema.get("required", [])
    properties = schema.get("properties", {})
    if ("effectiveFrom" not in required
            or {frozenset(branch.get("required", [])) for branch in alternatives}
            != {frozenset({"effectiveUntil"}), frozenset({"terminationConditions"})}
            or properties.get("terminationConditions", {}).get("minItems") != 1):
        errors.append("delegation: candidate end schema mismatch")
    return errors


def check_profiles(specification, manifests, pages, frozen=None, targets=None):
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
    if targets is not None:
        definitions = targets.get("targets", [])
        ids_in_vocab = [t.get("id") for t in definitions]
        if len(ids_in_vocab) != len(set(ids_in_vocab)):
            errors.append("duplicate conformance target identifier")
        claimable = {t["id"] for t in definitions if t.get("profileClaimable") is True}
        used = {t for m in manifests.values() for t in m.get("conformanceTargets", [])}
        if used != claimable:
            errors.append(f"target vocabulary/profile mismatch: {sorted(used ^ claimable)}")
        for entry in definitions:
            if not entry.get("profileClaimable") and entry.get("assessedWithin") not in claimable:
                errors.append(f"unscoped artifact target: {entry.get('id')}")
        section = specification.split("### 15.1 Conformance targets", 1)[-1].split("### 15.2", 1)[0]
        table_ids = re.findall(r"^\| `([a-z-]+)` \|", section, re.MULTILINE)
        if set(table_ids) != set(ids_in_vocab) or len(table_ids) != len(ids_in_vocab):
            errors.append("§15.1 target table/vocabulary mismatch")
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
        if manifest.get("permittedExclusions") != []:
            errors.append(f"{slug}: v0.10.0 profile permits no exclusions; change requires a new profile version")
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
    if not {f"GAAM-CONF-{n:03}" for n in range(7, 10)} <= set(manifests.get("foundation", {}).get("requirements", [])):
        errors.append("foundation: missing proposed conformance evidence rules")
    if set(manifests.get("foundation", {}).get("conformanceTargets", [])) != {"framework"}:
        errors.append("Foundation target must be the framework; documents are assessed within it")
    unmapped = expected_ids - mapped
    if unmapped:
        errors.append(f"unprofiled normative requirements {sorted(unmapped)}")
    return errors


def check_overlaps(register, specification):
    ids = set(re.findall(r"\*\*(GAAM-[A-Z]+-\d+):\*\*", specification))
    errors = []
    seen = set()
    if register.get("candidateEdition") != "0.10.0":
        errors.append("overlap register edition mismatch")
    for cluster in register.get("clusters", []):
        canonical = cluster.get("canonical")
        if canonical not in ids or canonical in seen:
            errors.append(f"overlap canonical missing or repeated: {canonical}")
        seen.add(canonical)
        for member in cluster.get("members", []):
            rid = member.get("id")
            if rid not in ids or rid in seen or member.get("relation") not in {"restatement", "complement"}:
                errors.append(f"overlap member invalid or repeated: {rid}")
            seen.add(rid)
    return errors


def main():
    manifests = {p.stem: json.loads(p.read_text()) for p in (PROFILE_DIR / "manifests").glob("*.json")}
    pages = {p.name.removesuffix("-profile.md"): p.read_text()
             for p in PROFILE_DIR.glob("*-profile.md")}
    ids = re.findall(r"\*\*(GAAM-[A-Z]+-\d+):\*\*", SOURCE.read_text())
    errors = check_profiles(SOURCE.read_text(), manifests, pages, FROZEN.read_text(), json.loads(TARGETS.read_text()))
    errors.extend(check_structure(SOURCE.read_text()))
    schemas = {p.name.removesuffix(".schema.json"): json.loads(p.read_text())
               for p in SCHEMA_BASE.glob("*.schema.json")}
    frozen_names = {p.name.removesuffix(".schema.json") for p in (ROOT / "schemas").glob("*.schema.json")}
    errors.extend(check_schema_set(schemas, frozen_names))
    errors.extend(check_outcomes(SOURCE.read_text(), schemas["decision-receipt"],
                                 json.loads(OUTCOMES.read_text())))
    errors.extend(check_lifecycle(schemas, json.loads(LIFECYCLE.read_text()),
                                  json.loads((ROOT / "vocabularies/lifecycle-states.json").read_text())))
    errors.extend(check_event_domains(schemas, {name: json.loads((VOCABULARIES / f"{name}.json").read_text())
                                               for name in ("governance-event-types", "appeal-states", "remedy-states")}))
    errors.extend(check_delegation_end(SOURCE.read_text(), schemas["delegation"]))
    overlaps = json.loads((ROOT / "candidate" / "v0.10.0" / "requirement-aliases.json").read_text())
    errors.extend(check_overlaps(overlaps, SOURCE.read_text()))
    schema = json.loads((ROOT / "candidate" / "v0.10.0" / "schemas" / "profile-manifest.schema.json").read_text())
    validator = Draft202012Validator(schema)
    for slug, manifest in manifests.items():
        errors.extend(f"{slug}: schema: {error.message}" for error in validator.iter_errors(manifest))
    claim_schema = json.loads((ROOT / "candidate" / "v0.10.0" / "schemas" / "conformance-claim.schema.json").read_text())
    Draft202012Validator.check_schema(claim_schema)
    target_definitions = json.loads(TARGETS.read_text())["targets"]
    expected_targets = {t["id"] for t in target_definitions if t["profileClaimable"]}
    if set(claim_schema["properties"]["target"].get("enum", [])) != expected_targets:
        errors.append("claim schema target enum differs from claimable vocabulary")
    if set(claim_schema["properties"]["profiles"]["items"].get("enum", [])) != {m["id"] for m in manifests.values()}:
        errors.append("claim schema profile enum differs from manifests")
    dependencies = claim_schema["properties"]["dependencyClaims"]["items"]["properties"]
    if set(dependencies["profile"].get("enum", [])) != {m["id"] for m in manifests.values()}:
        errors.append("dependency claim profile enum differs from manifests")
    if set(dependencies["target"].get("enum", [])) != expected_targets:
        errors.append("dependency claim target enum differs from vocabulary")
    parameter_base = ROOT / "candidate" / "v0.10.0"
    parameter_schema = json.loads((parameter_base / "schemas/declared-parameters.schema.json").read_text())
    Draft202012Validator.check_schema(parameter_schema)
    registry = json.loads((parameter_base / "vocabularies/declared-parameters.json").read_text())
    names = [entry.get("name") for entry in registry.get("parameters", [])]
    defined = set(parameter_schema["properties"]["effectClasses"]["items"]["properties"]["parameters"]["properties"])
    if registry.get("version") != "0.10.0" or set(names) != defined or len(names) != len(defined):
        errors.append("declared parameter registry/schema mismatch")
    for entry in registry.get("parameters", []):
        if not set(entry.get("usedBy", [])) <= set(ids):
            errors.append(f"parameter {entry.get('name')}: unknown requirement")
    example = json.loads((parameter_base / "examples/declared-parameters.json").read_text())
    errors.extend(f"parameter example: {error.message}" for error in Draft202012Validator(parameter_schema).iter_errors(example))
    inventory_check = subprocess.run([sys.executable, str(ROOT / "scripts/generate_v010_threat_inventory.py"), "--check"],
                                     cwd=ROOT, capture_output=True, text=True)
    if inventory_check.returncode:
        errors.append(inventory_check.stderr.strip() or inventory_check.stdout.strip() or "stale threat inventory")
    if errors:
        for error in errors:
            print(error)
        raise SystemExit(1)
    print(f"v0.10 profile candidate: PASS ({len(manifests)} profiles, {len(ids)}/{len(ids)} draft IDs mapped; 190 frozen IDs retained)")


if __name__ == "__main__":
    main()
