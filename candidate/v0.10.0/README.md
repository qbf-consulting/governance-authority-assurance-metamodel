---
title: "GAAM v0.10.0 Candidate Change Package"
artifact_type: "Versioned normative change preparation"
normative_status: "Candidate under validation; not the current edition"
nav_exclude: true
---
# GAAM v0.10.0 Candidate Change Package

The maintainer approved a new v0.10.0 Candidate normative baseline and the direction of breaking semantic corrections on 10 December 2026. These versioned artifacts are the **first profile-coverage increment** of that change package. Publication as the current specification, and claims against v0.10.0, require the remaining specification, schema, test, migration and release changes to agree. The current `release.json` still names v0.9.5 as the distribution and v0.9.0 as the normative edition.

The eight [profile manifests](profiles/manifests/) use distinct v0.10.0 identifiers. They map all 190 frozen v0.9.0 requirement IDs and the additional IDs in the [incomplete normative draft](specification.md). This draft adds a consequential-effect floor, time and freshness rules, agent data-channel boundaries, decision-to-enforcement binding, a Runtime Governance profile description and aligned outcome tokens. It does not establish the executable semantics or evidence needed for a release. A v0.10.0 Foundation target is the **governance framework**; controlled documents and packages are evaluated as artifacts within a framework until a distinct target contract exists. The Runtime Governance mapping includes conditional evidence/effect obligations. Requirements scoped to consequential or high-impact effects remain conditional on their normative applicability; membership alone does not make every framework an agent or high-impact system.

Existing v0.9.0 profile IDs and claims remain historical and are not rewritten. A claimant migrating to v0.10.0 must re-evaluate the additional mapped obligations, declare the applicable target and evidence, and issue a new claim. A passing manifest validator does **not** establish that those requirements are met, that the new profile's semantics are approved for current publication, or that an implementation is independently conformant.

Run `python scripts/validate_v010_profiles.py` and `python -m pytest tests/test_v010_profiles.py -q`. The checks reject removal of frozen IDs, missing or misassigned home requirements, unmapped draft IDs, bad dependency closure and page/count divergence. These are documentary and mapping checks, not execution tests of attenuation, injection resistance, expiry or replay. This package does not yet resolve the other findings in [review #135](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/issues/135).
