---
title: "GAAM v0.10.0 Candidate change decision and evidence gates"
nav_exclude: true
artifact_type: "Candidate change record"
normative_status: "Maintainer direction accepted; release decision pending"
---
# GAAM v0.10.0 Candidate change decision and evidence gates

**Status:** Maintainer direction accepted on 10 December 2026; detailed v0.10.0 contract and release acceptance pending. [Issue #135](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/issues/135) is the live finding and execution checklist; the checkpoint below records the source revision inspected on 16 December 2026.

**24 December evidence boundary:** The maintainer directed that independent implementation and evaluation evidence be deferred for v0.10.0. [Promotion policy 1.1](../../governance/promotion/promotion-gates.json) permits this for the Candidate edition with an explicit unverified disposition, bounded E1 claims, complete G1–G14 evidence and a separately attributable final-source decision. This direction is not itself that acceptance decision and does not change the v1.0.0 independent-report exit criteria. The integrated [author-side contract review](contract-review.md) is an input, not external evidence.

The maintainer approved a new Candidate normative baseline and breaking semantic corrections to address [review #135](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/issues/135). The approved licensing allocation is CC BY 4.0 for prose and governed content, Apache-2.0 for repository-authored code, schemas and executable conformance assets. PR #140 implemented that allocation. This decision does not claim a separate patent commitment for the specification or rights over third-party contributions.

For R29, the maintainer subsequently reported that neither he nor QBF Consulting LLP holds a known potentially relevant GAAM patent claim. The [candidate specification IPR statement](specification.md#intellectual-property-and-implementation-rights) records that limited assertion, the absence of a separate specification patent commitment, and the scope of the existing licences. This author-side statement is not an independent search or a grant of third-party rights. The final promotion decision must confirm it against the immutable v0.10.0 text and actual contributors; no OWFa form is represented as signed.

## Item 1 contract checkpoint

On main `d5c78de`, PRs #173–#178 have merged. Their candidate author-side changes cover agent task/tool strength and asserted state binding; the 13 historical schema families plus three candidate-only families; receipt conditions; extension non-override semantics; package effective-period intake; and exact claim requirement sets against directly claimed manifests. The last PR passed 222 Python tests, 328 repository checks, candidate mapping of 281/281 draft IDs with 190 frozen IDs retained, DCO and PR Validate. The [traceability catalogue](requirement-traceability.json) still identifies 129 testable IDs without executable references. Post-merge main Validate, Pages and release-workflow checks passed; the release workflow did not publish v0.10.0.

| Item 1 gate | State at this checkpoint | Remaining proof or decision |
|---|---|---|
| Agent delegation and candidate consumers | Candidate rules and structural negative paths implemented | Canonical state projection, authenticated current state and operational reauthorisation are unverified. |
| Canonical schema/text parity | Sixteen-family author-side structural audit maps enumerated obligations, conditional branches and tested limits; a deeper claim-family field audit exists. Specific receipt/package discrepancies were corrected. | Field-level review of the other families, final examples, cross-artifact consumer semantics and final-source acceptance remain open. |
| Extensions and identifiers | Override attempts rejected in five tested candidate consumer paths; distinct QBF-host candidate schema IDs exist | Authenticate extension ownership/activation, extend consumer coverage, publish and resolve final IDs, disposition the unregistered `urn:gaam:` usage and historical resolver risk. |
| Profiles, parameters and precedence | Claim list/target/dependency checks and declared parameter intake exist | Verify conditional applicability, threshold legitimacy, actual runtime use, final ID migration and cross-artifact precedence. |

These are draft mechanisms and author-side tests, not a claim of normative promotion, independent implementation or authorization. The current publication remains edition 0.9.0 / distribution 0.9.5. The final specification, schemas, vocabulary, migration and release evidence must be reviewed on one immutable source head.

## Compatibility decision

The v0.9.0 normative edition, its schema `$id`s, profile identifiers and claims retain their historical meaning. A corrected v0.10.0 edition uses distinct profile and schema identifiers. A distribution version is not a normative edition. No existing claim is upgraded by changing a release number, changing a URL or passing a draft validator.

The [proposed draft](specification.md) changes profile coverage and target semantics, establishes a consequential-effect classification floor, defines time and freshness boundaries, separates data-channel content from authority, and binds admission decisions to effects and enforcement. These are compatibility-significant because they can invalidate behaviour previously accepted under v0.9.0. They are proposed contractual details, not an assertion that the full release has been accepted.

## Threat, privacy and assurance consequences

The intended fail-safe boundary rejects authority laundering from retrieved content, widened or unfamiliar delegation scope, expired or replayed admissions, and stale status. A schema-valid digest does not authenticate an issuer or prevent replay; a subset result does not establish parent authority; and a linked framework claim does not prove that it governs a specific agent. Receipt references can create cross-context correlation and require purpose-bound access and minimisation. The threat register, privacy controls, and raw positive and negative conformance vectors still need to match the final obligations.

## Evidence and release gates

Author-side validation presently checks draft identifier/profile closure, structural schema constraints, a limited exact-set scope comparison, claim-link consistency, and [catalogue](requirement-traceability.json) freshness. The catalogue explicitly reports testable requirements without executable references and does not claim requirement-specific verification. Before replacing the current normative pointer, the remaining review findings must be dispositioned against a complete versioned specification and schema set; normative IDs, profiles, vocabularies, traceability, examples and tests must agree; migration and historical resolution must work; and the release head must pass repository CI and publication checks. An explicit release decision then records the final source commit and compatibility boundary. The v1.0.0 independent-implementation exit criteria remain distinct from this Candidate release decision.

This record is the rationale for undertaking the versioned correction, not a waiver of the repository's evidence and release gates. The [migration note](migration.md) lists current consumer actions and the dependencies that prevent production migration today.
