---
title: "Candidate profile applicability and precedence"
nav_exclude: true
artifact_type: "Candidate contract guide"
normative_status: "Derived from candidate specification and manifests"
---
# Candidate profile applicability and precedence

The versioned manifests define profile composition. A profile claim concerns its actual target and subject; a dependency claim has a separate subject and requirement set. An artifact assessed within a target is not itself a profile-claimable target. The [target vocabulary](vocabularies/conformance-targets.json) and the candidate claim intake constrain these relationships. This table restates the current manifest values; the manifests remain authoritative for exact membership and permitted exclusions.

| Profile | Directly claimable targets | Required dependency | Mapped IDs |
|---|---|---|---:|
| Foundation | `framework` | None | 159 |
| Trust Graph | `registry`, `trust-graph-service` | Foundation claim for governing framework | 30 |
| Machine-Actionable Governance | `governance-package`, `policy-engine` | Foundation claim for governing framework | 33 |
| Continuous Assurance | `assurance-service`, `governed-system` | Foundation claim for governing framework | 21 |
| Runtime Governance | `runtime-enforcement-point`, `policy-engine` | Foundation claim for governing framework | 30 |
| Delegated Authority | `authority-service`, `delegation-service` | Foundation claim for governing framework | 35 |
| Agentic Systems | `agent`, `agent-platform` | Foundation claim for governing framework | 55 |
| High-Impact Systems | `high-impact-system` | Foundation claim for governing framework | 26 |

A direct claim lists the union of all directly claimed manifests' requirement IDs, minus only expressly permitted exclusions. All eight v0.10.0 candidate manifests permit no exclusions. The manifest schema, profile validator and claim intake reject an attempted same-version exclusion list; changing that policy requires a new governed profile version. Conditional requirements remain listed and are judged against the target and context; they do not silently disappear. A Foundation dependency is evaluated as a separate framework claim and does not confer its target, level or evidence on an agent, engine or other subject. A profile combination requires a target allowed by every directly claimed profile. The candidate claim CLI checks these structural relationships on supplied records. It also rejects a same-version manifest whose filename, ID, requirement set, Foundation dependency or exclusion list differs from the local checked contract; a duplicate manifest is not silently collapsed. This is local copy consistency, not proof that the crosswalk or framework is authentic, governs the subject, or that a referenced claim is current.

## Parameter and interpretation order

1. The candidate specification defines substantive obligations and the profile manifests define their mapped IDs, targets and dependencies. The applicable schema and vocabulary define machine-readable shape and tokens. Tests are evidence, not an authority that changes those contracts.
2. GAAM-GF-030 requires the governing framework's effect-class declaration and assessment rule. The embedded declaration and digest-checked package artifact agree field for field and identify the exact framework revision; a requirement-specific entry may supplement an obligation **only when its ID is not mapped to a named effect-class parameter** in the candidate parameter vocabulary. This prevents even a same-value entry from changing the named parameter through its free-text rule. It cannot relax the high-impact full-receipt and fail-closed floors. The Foundation-only path uses the Primary Document instead of claiming a machine-actionable declaration. Structural intake does not establish the classification floor in GAAM-EFF-003; see the [parameter and effect floor review](parameter-effect-floor-review.md).
3. GAAM-GF-027 governs extension ownership, semantics, applicability and activation. A syntactically valid HTTP(S) key is not proof of owner control or activation. Unknown, inactive or conflicting extension data cannot change core authority, scope, status, outcome, obligations, parameters or profile claims. A changed core meaning needs a governed versioned amendment.
4. A schema/text divergence takes the more restrictive reading under GAAM-DIV-001 and is recorded with source versions and impact. A schema-invalid artifact never passes structural validation because of a text interpretation. A matching package digest establishes local copy identity only; it does not make a parameter legitimate or a decision authorized.

The [requirement crosswalk](requirement-migration.json) gives exact old/new profile membership for every ID. An unchanged ID or local `gaam:` token does not transfer a historical claim. Final published `$id` bytes, real extension registration and independently validated consumer behavior remain promotion evidence, not implications of this guide.

**Activation boundary for this edition:** The candidate itself registers or activates no decision-affecting extension. Its schemas accept namespaced data for preservation, and the tested candidate consumers ignore it for core decisions and claims. A framework that later activates an extension must publish the owner, version, semantics, affected artifacts and effect classes, and activation state under GAAM-GF-027; absent that governed record the value remains non-authoritative. The lack of an active extension registry therefore does not imply permission to override the candidate core, and it need not block assessment of the core contract.

**Governance package boundary:** The package `integrity.manifest` points to a digest-checked JSON artifact containing `packageId`, `frameworkId`, `frameworkVersion` and an `artifacts` array of exact `{id, sha256}` entries for every other listed artifact. The manifest excludes itself to avoid a circular digest. The `profiles` list identifies profiles represented by the package; it is not itself a conformance claim. For each listed non-Foundation profile, `profileClaims` names a digest-checked JSON artifact containing `claim` and `dependencies` in the candidate claim-bundle format. A composite bundle may support multiple listed profiles, but an additional profile in that bundle must also appear in the package list; each listed non-Foundation profile has a mapping. Run `validate_package.py package.json --at RFC3339-INSTANT` to check the local artifacts and the separate Foundation claim for the package's `frameworkId`. The assessment instant is supplied by the caller, not proof of a trusted clock. A Foundation-only package retains the local declaration example path. This check does not authenticate the package publisher, establish framework revision authority, live status, issuer authenticity or evidence sufficiency.
