---
title: "GAAM v0.10.0 candidate evidence-gap triage"
nav_exclude: true
artifact_type: "Author-side evidence routing"
normative_status: "Candidate; no conformance disposition"
---
# GAAM v0.10.0 candidate evidence-gap triage

The [machine-readable triage](evidence-triage.json) lists **exactly the 129 testable requirement IDs without an executable reference** in the generated [candidate traceability catalogue](requirement-traceability.json). It is regenerated from that catalogue and checked in CI. All 129 remain `unresolved`; the triage does not lower a requirement, add test evidence, or establish that the 104 other `reference-only` rows are verified. The catalogue has 281 IDs in all, of which 177 have `not-established` and 104 have `reference-only` evidence states.

| Route | IDs | Evidence needed before a requirement-specific conclusion |
|---|---:|---|
| Final artifact schema and document content | 54 | Exercise the final versioned schema or controlled document with a valid case and omission/contradiction cases for the actual requirement; review semantic duties that JSON Schema cannot express. |
| Raw consumer positive, negative and boundary | 32 | Exercise the relevant decision or effect consumer on real inputs, including stale, forged and contradictory evidence. A pre-digested flag or partial comparator is not an enforcement result. |
| Structural plus contextual consumer and review | 43 | Combine artifact checks with applicable authority, policy, operational or affected-party evidence. A structural pass cannot substitute for the contextual judgment. |

The **first review wave** selects 20 IDs whose missing evidence bears directly on the consequential findings in #135. This is a sequencing judgment, not a severity grade or permission to defer the other 109 IDs.

| Review wave reason | Exact IDs | Why examine early |
|---|---|---|
| Parameter and effect floor | GAAM-GF-030, GAAM-EFF-003 | A declared threshold or effect label can conceal an unsafe policy choice. |
| Time and replay | GAAM-TIME-001–004, GAAM-RUN-010–011 | A valid-looking receipt can be expired, stale or consumed; the composed CLI test shows that `maxUses: 1` is not enforced. |
| Agent data and state | GAAM-AGT-023–025, GAAM-AGT-027 | Data-channel content and an asserted agent identity can be mistaken for operative authority. |
| Revocation | GAAM-DEL-015, GAAM-LIFE-006 | A previously issued decision or descendant delegation can outlive its source authority. |
| Privacy and redress | GAAM-PRIV-003–005, GAAM-RED-009 | Schema-valid receipt views can remain linkable; explanation and challenge delivery need actual evidence. |
| Outcome and claim | GAAM-OUT-002, GAAM-CONF-007 | Vocabulary or claim structure can pass while admission semantics or dependency authority remain unverified. |

The [time and replay review](time-replay-evidence-review.md) examines six first-wave IDs against the candidate CLIs, including a near-expiry false-success boundary and a repeated single-use receipt. It records partial observations and material missing evidence; none of the six leaves the unresolved set.

The [parameter and effect floor review](parameter-effect-floor-review.md) examines GAAM-GF-030 and GAAM-EFF-003. The candidate schema now rejects requirement-specific aliases for named effect-class parameters; a renamed value-transfer class still passes structural package intake without establishing its consequential classification. Both IDs remain unresolved.

The [agent data and state review](agent-data-state-evidence-review.md) examines GAAM-AGT-023–025 and GAAM-AGT-027. A receipt can now carry purpose-labelled material input references, but optional carriage cannot prove completeness, trusted decision-point admission or authenticated agent-state continuity. All four remain unresolved.

For every ID, an assessor must record the subject and version, the actual consumer or controlled artifact, positive and adversarial observations where applicable, the applicable policy/context, the residual limits, and an attributable disposition. `unassessed` in the generated routing means outside the first wave; it is not low impact or permission to defer evidence. If a test reference is added or an ID leaves the gap set, this triage fails its generated check until the changed evidence is reviewed. Requirement-specific verification and release impact need separate decisions on the final source head. The independent E2/E3 maturity gates for v1.0.0 remain distinct from this v0.10.0 Candidate release assessment.

The [grouped release-materiality review](release-materiality-review.md) now examines the 109 IDs outside the first wave by exact ID and explains which contract or downstream implementation question each group raises. It does not change this generated evidence routing or count a requirement as verified; the `unassessed` value here remains the first-wave routing marker, while the separate review records the author-side materiality judgment.
