---
title: "GAAM v0.9.0 to proposed v0.10.0 migration"
nav_exclude: true
artifact_type: "Preliminary migration guidance"
normative_status: "Incomplete candidate; no v0.10.0 claim yet"
---
# GAAM v0.9.0 to proposed v0.10.0 migration

**Current publication:** specification edition v0.9.0, distribution v0.9.5. **Proposed:** v0.10.0 Candidate, incomplete and not claimable. Keep v0.9.0 artifacts and evidence under their original identifiers for historical interpretation.

At the transition, the first release of a v0.10.0 normative edition will also be distribution v0.10.0, with semantic and canonical artifact versions v0.10.0. Later maintenance patches may carry the unchanged v0.10.0 edition and must display both numbers. The release workflow checks this identity boundary; the rest of the versioned validators and publication pipeline still need migration before the draft can be promoted.

| Consumer surface | Proposed change | Migration action |
|---|---|---|
| Profile claims | Eight v0.10.0 manifest IDs change obligation coverage; 66 formerly unprofiled source IDs are mapped and additional draft IDs exist. | Reassess the target against the new mapping and issue a new claim with fresh evidence. Do not relabel an old claim. |
| Claimed requirements | A v0.10 claim declares the exact mapped requirements of its directly claimed profiles, less only exclusions the manifests permit. Conditional requirements stay listed, with applicability assessed in context. | Regenerate the set from the versioned manifests for the target; do not copy a partial v0.9 list or use an exception to omit a requirement. Reassess dependency claims on their own subjects and mappings. |
| Foundation target | Old Foundation allowed `framework`, `document`, `package`; the proposal claims Foundation for `framework`. | Assess controlled documents within a framework claim. Determine whether an old `package` was a governed artifact or an independently claimable `governance-package`; there is no automatic translation. |
| Other profile targets | The candidate [target vocabulary](vocabularies/conformance-targets.json) limits profile claims to the declared target tokens. | Select the actual assessed subject. Artifact-level review of a decision, receipt or authority record is not a profile claim for the whole service. |
| Composed claims | A non-Foundation claim references a distinct Foundation claim and identifies its governing framework. | Bind the dependency to the actual framework subject and re-evaluate its status and validity at assessment time. A reference or digest alone is not proof of applicability or issuer authority. |
| Machine-readable artifacts | All thirteen historical canonical schema families have distinct candidate `$id`s, alongside three candidate-only schemas; complete field-by-field text parity and consumer migration remain open. | Preserve old schemas for old artifacts. Prototype the new fields on separate artifacts, verify digest and replay semantics outside JSON Schema, and wait for audited parity and integrated validation before operational migration. |
| Decision outcomes | The v0.10.0 candidate has a separate nine-token vocabulary whose list is checked against the normative text and receipt schema. | Keep v0.9.0 decisions interpreted under their original edition. Bind a new claim to the candidate vocabulary and prove actual admission, conditional, restrictive and non-admitting behavior separately; token parity is not enforcement. |
| Receipt context | The closed candidate schema has optional GAAM-RUN-013 fields for decision maker, delegation and verification references, rule versions and obligations; these cannot be inferred from the accountable party, policy or evidence references. | Issue a new assessed receipt when these details matter. Do not relabel an old receipt or treat a supplied reference as proof that verification occurred or an obligation was fulfilled. |
| Governance package period | GAAM-MAG-002 requires an effective period. The candidate package now carries explicit start and end instants, with an empty or reversed interval rejected by its intake. | Do not relabel a v0.9 package without the period. Establish the governed v0.10 period and reassess applicability at the actual decision time; structural intake does not establish current status or publisher authenticity. |
| Redress artifacts | Draft appeal and remedy schemas use distinct v0.10 state vocabularies; systemic remedies can begin without an appeal and pending remedies cannot claim completion. | Re-evaluate old redress records against their original edition. Do not relabel an old `issued` or `remediated` lifecycle state as a v0.10 appeal outcome or completed remedy without a new assessed record. |
| Agent governance identity | The draft identity shape requires model version, instruction/toolset/state digests, memory configuration and accountable parties. | Inventory material state inputs and current delegations. Do not transfer a v0.9 agent record or delegation by supplying digest-shaped strings; canonical state projection, digest verification and live delegation-to-state comparison remain unresolved. |
| Delegation end | Candidate GAAM-DEL-001 identifies an effective start and either an explicit end instant or one or more termination conditions; if both apply, the earliest termination controls. The frozen 0.9 text and schemas retain their original interpretation. | Reassess each old delegation under the new edition; a condition-only grant requires evidence that the condition has not occurred at the decision time. Structural acceptance of a condition string is not current authority. |
| Evidence records | The draft evidence shape distinguishes issuer from source and carries integrity and confidentiality metadata. | Preserve historical records under their original schema. Re-establish issuer authority, source provenance, actual artifact integrity, freshness and handling policy before relying on a migrated evidence record; metadata alone is insufficient. |
| Governance events | The draft event shape declares `artifactKind` and constrains event and state tokens, including redress states. | Preserve historical event records. Reconstruct authorized transitions from the governing framework and evidence; a schema-valid state change is not proof of sequence, authority or operational effect. |
| Runtime decisions | Proposed classification, time, authority-source and enforcement rules can reject previously admitted effects. | Inventory effect classes, including the minimum consequential floor; declare time/freshness bounds; locate admission enforcement and status sources; test positive, negative and boundary cases before switching policy. |
| Evidence levels | Draft §15.6 distinguishes conformance evidence levels from contextual assurance. | Re-evaluate each claim against its lowest supported level and dependency evidence; an `independent` label is not an independent assessment. |
| Identifiers and publication | Frozen v0.9 schema IDs remain historical; draft schema IDs use a QBF host. | Do not rewrite archived artifacts. Verify candidate ID resolution, provenance and publication integrity before migration; the final mapping and trust anchor remain pending. |
| Extensions | Candidate GAAM-GF-027 requires declared ownership, version, semantics, applicability and activation for an extension used in a decision or claim. | Treat unknown or inactive extension values as non-authoritative data; do not map an old extension key to a core override. Reassess prior claims or decisions that relied on extension semantics against governed v0.10 registration and core obligations. A valid HTTP(S) key is not evidence of control of its host. |

## Rollout boundary

During a candidate assessment, record newly encountered schema/text conflicts in the narrative implementation report as `knownDivergences`, with the exact edition, schema identifier, requirement, restrictive interpretation and effect on the claim. The [candidate register](schema-text-divergences.json) contains two verified historical examples, not a complete parity audit. A separate [draft v0.10.0 report schema](schemas/implementation-report.schema.json) encodes this disclosure. Its [candidate-only intake](validate_report.py) checks local structure and evidence integrity against a distinct v0.10 manifest schema, without issuing an acceptance verdict or feeding the current v0.9.5 readiness evaluator. The frozen machine-readable implementation-report schema is fixed to edition 0.9.0 and has no `knownDivergences` field; do not add it to a v0.9.0 JSON report or claim that such a report is a v0.10.0 assessment. Independent evidence review, authority to accept and final readiness integration remain migration work.

Maintain v0.9.0 evaluation for historical claims while piloting v0.10.0 on isolated artifacts. Never interpret a v0.9.0 profile identifier as the new obligation set. Treat a draft validator's positive result as structural evidence only. Publish a final cross-edition mapping, release notes and recovery procedure when the complete v0.10.0 release is validated. Existing evidence may be reused only after its subject, edition, configuration, time, provenance and applicability are re-established; otherwise request fresh evidence.

## Not ready for operational migration

The candidate lacks a complete schema set, an authenticated decision-receipt verification and atomic replay contract, a full scope algebra, live authority/status integration, requirement-specific tests for the [reported gaps](requirement-traceability.json), threat/privacy disposition, and final publication evidence. These are dependencies, not approvals being withheld. [Review #135](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/issues/135) remains the tracking record.

## Emergency review and high-impact notice

A v0.9.0 emergency-authority assessment that only documented a reviewable route must be re-evaluated against v0.10.0 conflict-controlled review. For high-impact effects, a notice arrangement alone does not establish delivery: a claimant must show notice where lawful and practicable, or a recorded basis for withholding or delay and an alternate review route. A receipt reference must resolve to an existing receipt for the effect; a dangling reference does not satisfy GAAM-RUN-005. These are breaking normative readings of GAAM-AUTH-008 and GAAM-RED-002; historical claims are not upgraded.

## Parameter package binding

A v0.10.0 package now carries an effect-class declaration with the same framework identifier and a local artifact list. Candidate intake rejects duplicate artifact IDs or paths and checks local artifact digests, but does not authenticate the publisher or the package integrity statement; downstream consumers must not treat a structural pass as governance acceptance or runtime authorization. Historical v0.9.0 packages retain their schema and meaning.

## Versioned authority, assurance, runtime and profile schemas

The v0.10.0 schemas for these four artifact families use distinct identifiers. An authority assertion now carries a typed `structuredScope`; a runtime envelope identifies its framework, principal, effect class and parameter declaration. These fields are new candidate requirements for structural intake, so historical v0.9.0 artifacts cannot be mechanically relabelled. Assessments must still resolve the actual source authority, policy, state and applicable declaration before effect admission.

## Raw authority-path comparison

The v0.10.0 example comparator requires both parent authority and child delegation artifacts and explicit bounded periods. It refuses nonempty opaque scope fields, unknown scope dimensions and a child that outlives or widens the parent. It does not establish that the parent source is legitimate, the external status is current or the requested effect is admissible under policy and context. Consumers must retain these separate checks and must not turn `partialPathConsistent` into `permit`.

## Affected-party language and accessibility

The candidate adds GAAM-RED-010 for notices and explanations, and selected human-readable schema fields accept a language-tagged object while retaining plain strings. A plain string passing the schema does not establish availability in an official or usable language, nor WCAG conformance. Claimants must provide separate delivery and accessibility evidence.

## Revocation between decision and enforcement

GAAM-DEL-015 treats descendants under `explicit-review` as suspended for consequential effects while review is pending, unless a recorded GAAM-CONF-005 exception authorises continued operation. GAAM-LIFE-006 invalidates an unenforced decision after authority suspension or revocation and requires current-state reevaluation. The candidate comparator rejects a revoked supplied authority even when a prior receipt says `permit`; it cannot authenticate the status source or prove that a downstream enforcement point did so. Migration requires explicit status observations at enforcement and a new decision after a relevant state change.

## Privacy and affected-party receipt views

Before disclosing v0.10 receipts or evidence outside the deciding party, classify person identifiers by relying context, replace unnecessary cross-context identifiers with pairwise or pseudonymous values, and record a purpose and access scope for any necessary linkage. High-impact harm aggregation needs declared retention and access controls and a documented reason where individual linkage is needed. Provide an affected-party explanation view with the reason, applicable policy and review route while withholding unrelated identities and confidential evidence. Existing v0.9 receipts do not gain these properties by relabelling. The candidate schema permits stable strings and free-text redaction markers, so a schema pass does not establish these obligations or verify a salted commitment; review the actual disclosure and aggregation paths separately.

## Concrete effect binding experiment

The candidate comparator demonstrates that an enforcement target and the concrete effect parameters can be compared with a receipt digest under a narrowly declared JSON projection. Existing receipt digests are not presumed to use that projection. A full migration needs a normative cross-implementation projection, receipt issuer/integrity verification, current authority/status, validity-time evaluation and atomic nonce/use-count storage at the actual enforcement point. The comparator returns only structural consistency and cannot establish replay prevention or authorization.

A v0.10 receipt must include an explicit `conditions` array, empty only when no conditions apply; `permit-with-conditions` requires at least one. A historical receipt without the field retains its original validation contract and must not be relabelled as a candidate receipt. Neither an empty list nor a nonempty string proves that downstream enforcement applied the condition.

## Agent task, tool and state binding

The v0.10.0 candidate strengthens GAAM-AGT-006/007 for high-impact agent effects and requires a documented equivalent-or-stronger exception for other agent effects. A v0.10 delegation declares the delegate kind and binds an agent delegate to an asserted governance state digest; a material state change suspends consequential use pending reassessment and reauthorisation. An old delegation without the kind/digest cannot be relabelled as v0.10, and a stable agent identifier is insufficient. The candidate cross-record check compares supplied assertions only. Operational migration needs a governed state projection, artifact authenticity, current identity/status source and an enforcement path that suspends the old delegation and records reauthorisation; an extension field cannot override these obligations.
