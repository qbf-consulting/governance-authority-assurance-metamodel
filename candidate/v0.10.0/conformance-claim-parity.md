---
title: "Candidate conformance-claim text/schema parity audit"
nav_exclude: true
artifact_type: "Candidate parity evidence"
normative_status: "Author-side audit; incomplete candidate"
---
# Candidate conformance-claim text/schema parity audit

**Scope and baseline:** candidate specification, `conformance-claim.schema.json`, profile manifests and `validate_claim.py` on main `881dc26` (18 December 2026). This audits the fields named by GAAM-CONF-007 and the directly related claim rules. It is one of the thirteen historical artifact families, not a parity certificate for the complete schema set. The frozen v0.9.0 claim schema and old claims retain their original interpretation.

The table distinguishes a field's machine-readable representation from the truth of the claim it carries. “CLI” refers only to candidate bundle intake; a positive `structurallyConsistent` result is not a conformance judgment.

| GAAM-CONF-007 item | Candidate representation and check | Remaining semantic or evidentiary boundary |
|---|---|---|
| Claimant | Required nonempty `claimant`, distinct from required `issuedBy`; direct and dependency omission rejected by the claim CLI. | Neither identifier is authenticated, and the right to make or issue the claim is unverified. |
| Target | Required `target` from the profile-claimable target vocabulary; CLI compares each direct profile manifest's `conformanceTargets`. | Correct target classification and the actual assessed subject remain external evidence. |
| Subject and governing framework | Required `subjectId`; `governingFramework` is required when a non-Foundation profile is present. CLI compares the Foundation dependency's `subjectId` to that identifier. | The referenced framework's real authority over the subject is not established. |
| Specification version | Required `gaamVersion` fixed to `0.10.0`; optional `releaseVersion` is a separate distribution identifier. | Presence does not make the draft edition published or claimable. |
| Profiles | Required nonempty, unique versioned `profiles`; CLI checks target compatibility against the manifests. | A listed profile does not establish its requirements were satisfied. |
| Dependency claims | Required `dependencyClaims` array; each entry names profile, target and claim reference. CLI resolves the supplied record and checks ID, target, profile, subject relation, status, validity and declared level floor recursively. | The entry itself does not carry the dependency subject/status; they are read from the supplied record. Issuer authenticity, live withdrawal and evidence-supported level remain unverified. |
| Applicable requirements | Required nonempty unique `applicableRequirements`; CLI checks exact direct-manifest union less only permitted exclusions, and applies the same check to dependencies. | Conditional applicability and actual requirement satisfaction require contextual assessment. |
| Assessment method | Required nonempty `assessmentMethod`. | Method adequacy is not evaluated by schema or CLI. |
| Evidence | Required nonempty `evidence` references and `evidenceLocation`. | Resolution, provenance, freshness, completeness and sufficiency are not proved by reference presence. |
| Evaluator | Required nonempty `evaluator`; `assessmentIndependence` is separately enumerated. | Identity, competence, conflicts and independence are unverified. |
| Date and validity | Required RFC 3339 `issuedAt` and `reviewBy`; CLI tests the declared evaluation instant within `[issuedAt, reviewBy)`. | No authoritative status source or historical observation is authenticated; a claimed future review date is not assurance of currency. |
| Limitations | Required `limitations` array, which may be empty. | Empty does not prove a limitation audit was done or that disclosure is sufficient. |
| Status and withdrawal | Required enumerated `status` and nonempty `withdrawalMechanism`; CLI rejects a supplied claim whose status is not `active`. | A self-reported active label and withdrawal route do not establish live status or effective revocation. |

**Other claim rules:** GAAM-PROF-001's version, target, mapping and exclusion shape is represented and the candidate CLI checks mapping/dependency relationships. GAAM-CONF-001's scope is represented by target and subject, but the CLI cannot prevent an external presentation that generalises it. GAAM-CONF-004's evidence sufficiency is not machine-proved. GAAM-CONF-005's exception rationale, authority, duration, risk, control and review date are not established by optional string `exceptions` references or an exclusion list; they require resolved governed records and assessment. GAAM-CONF-008's declared dependency-level floor is checked, while support across requirement evidence remains unverified. GAAM-CONF-009's schema rejects L4 labelled `self`, but an `independent` label is not an independence assessment or a scoped report.

**Adversarial boundary:** `tests/test_v010_claim_links.py` exercises a missing claimant on both direct and dependency records, a claimant distinct from issuer, omitted/extra requirements, unrelated or stale Foundation dependencies, a same-version manifest that suppresses the Foundation dependency, and a declared level above its dependency. The shared manifest loader also makes `validate_report.py` reject that substitution. `tests/test_v010_claim_target.py` covers target and edition shape. A structurally accepted bundle can still carry fabricated issuer/claimant identifiers and unverified evidence pointers. No test result here proves those assertions or closes R16/R18 evidence gaps.

**Disposition:** The identified claimant field mismatch was corrected in PR #192 and recorded in `schema-text-divergences.json`; the remaining items above are semantic/evidence limitations or unresolved cross-record obligations, not waivers. The [sixteen-family structural audit](schema-parity-audit.md) now maps the other families' enumerated obligations and limits at a coarser level. Equivalent field-level review for each family, cross-artifact consumer verification and final-source acceptance remain open.
