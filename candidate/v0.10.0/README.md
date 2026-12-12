---
title: "GAAM v0.10.0 Candidate Change Package"
artifact_type: "Versioned normative change preparation"
normative_status: "Candidate under validation; not the current edition"
nav_exclude: true
---
# GAAM v0.10.0 Candidate Change Package

The maintainer approved a new v0.10.0 Candidate normative baseline and the direction of breaking semantic corrections on 10 December 2026. These versioned artifacts are incomplete proposals. Publication as the current specification, and claims against v0.10.0, require the remaining specification, schema, test, migration and release changes to agree. The current `release.json` still names v0.9.5 as the distribution and v0.9.0 as the normative edition.

The [change decision](change-decision.md) records the approved direction and the remaining release gates. The [preliminary migration note](migration.md) identifies affected consumers and explains why the current draft cannot be used for operational migration.

The eight [profile manifests](profiles/manifests/) use distinct v0.10.0 identifiers. They map all 190 frozen v0.9.0 requirement IDs and the additional IDs in the [incomplete normative draft](specification.md). This draft adds a consequential-effect floor, time and freshness rules, agent data-channel boundaries, decision-to-enforcement binding, a Runtime Governance profile description and aligned outcome tokens. It does not establish the executable semantics or evidence needed for a release. A v0.10.0 Foundation target is the **governance framework**; controlled documents and packages are evaluated as artifacts within a framework until a distinct target contract exists. The Runtime Governance mapping includes conditional evidence/effect obligations. Requirements scoped to consequential or high-impact effects remain conditional on their normative applicability; membership alone does not make every framework an agent or high-impact system.

Existing v0.9.0 profile IDs and claims remain historical and are not rewritten. A claimant migrating to v0.10.0 must re-evaluate the additional mapped obligations, declare the applicable target and evidence, and issue a new claim. A passing manifest validator does **not** establish that those requirements are met, that the new profile's semantics are approved for current publication, or that an implementation is independently conformant.

A separate [draft implementation-report schema](schemas/implementation-report.schema.json) identifies v0.10.0 and records known schema/text divergences. Its [candidate-only intake](validate_report.py) checks local structure and evidence integrity without producing acceptance or feeding the current v0.9.5 readiness pipeline. It does not prove that all divergences were discovered or that evidence is authentic and sufficient. See the [migration note](migration.md) for the reporting and ingestion boundary.

The [scope comparator](scope.py) and [claim-link check](validate_claim.py) are intentionally narrow executable examples. The former checks strict typed attenuation; the latter compares profile targets and declared dependency records. Neither admits an effect nor establishes conformance.

Run `python scripts/validate_v010_profiles.py`, `python scripts/generate_v010_traceability.py --check` and `python -m pytest tests -q`. The [candidate requirement catalogue](requirement-traceability.json) derives section and profile mappings from this draft and carries forward historical test references without asserting requirement-specific verification. It lists each testable requirement without an executable reference as a gap linked to [review #135](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/issues/135). The checks reject removal of frozen IDs, unmapped draft IDs, bad dependency closure, page/count and target-vocabulary drift. They are not execution evidence for attenuation, injection resistance, expiry or replay.

The [requirement overlap register](requirement-aliases.json) distinguishes exact restatements from complementary duties. A shared topic does not permit a profile claimant to omit an independently applicable obligation.

The [declared-parameter draft](vocabularies/declared-parameters.json) and [candidate-only intake](validate_parameters.py) make effect-class thresholds structurally checkable, including high-impact fail-closed and full-receipt floors. The [candidate package](schemas/gaam-package.schema.json) and [structural intake](validate_package.py) bind an embedded declaration to the framework identifier. The synthetic package checks listed artifact bytes against declared digests but does not authenticate who published the package or prove that a framework selected legitimate values.

The [raw single-hop authority path comparator](evaluate_authority_path.py) accepts a versioned authority and delegation artifact, timestamp and requested effect. It checks typed scope attenuation, parent link, explicit active state, half-open time bounds, prohibition and the effect class. Its output is `partialPathConsistent`, never an authorization decision. An unauthenticated issuer, policy/context mismatch, stale external status or a hidden parent authority cannot be resolved by this local comparator. The [synthetic input](examples/authority-path.json) is a test vector, not an operative grant.

The [candidate threat inventory](threat-inventory.json) indexes all 36 threat examples named in the graph, risk and security lists. Every entry records an unresolved test gap; list membership and association to a section-level requirement do not show that a control works. The v0.9.0 seven-entry threat register remains historical.

The [unenforced-decision check](check_unenforced_decision.py) compares a receipt to a supplied current authority artifact at enforcement time. It fails on revoked/suspended state, missing or stale status observation, expiry, wrong authority and non-admitting outcome. The result is a partial structural consistency observation, not authorization: the status source, receipt integrity, effect digest, nonce use and conditions are not authenticated or enforced by this example.

The [R25 privacy disposition](privacy-disposition.md) records the proposed cross-context disclosure, aggregation and explanation obligations with a positive and negative scenario. It is an author-side candidate disposition, not an independent privacy review. The current receipt schema does not enforce pairwise identifiers, controlled exceptions or commitment verification; structural validity must not be read as privacy conformance.
