---
title: "Evidence-Gated Promotion Governance"
nav_exclude: true
artifact_type: "Repository governance"
normative_status: "Repository governance"
---
# Evidence-Gated Promotion Governance

{% include gaam-meta.html %}

This directory governs how GAAM research, experimental artefacts, draft profiles and future-enhancement findings may be considered for later normative adoption. It does **not** promote any current research artefact and it does not change GAAM v0.9.0 conformance.

## Authority boundary

The future-enhancement register records research dispositions. A value such as `promote-to-profile` means that an item is sufficiently bounded to enter future profile review; it is **not** approval of a normative profile. Normative adoption requires a separate promotion candidate, complete gate evidence, an attributable promotion decision, and a release-managed change when the target is normative.

## Lifecycle

```text
research
  -> prototype
  -> implementation-tested
  -> promotion-candidate
  -> public-review
  -> accepted | deferred | rejected
  -> normative-change-package
```

Only records stored in `candidates/` and `decisions/` are operational promotion records. Files under `examples/` are synthetic and can never satisfy a promotion gate.

An operational candidate identifies exactly one source: a registered `enhancementId` for a future-enhancement proposal, or `sourceReviewIssue` for the edition-wide correction tracked by #135. The latter must cite the exact issue URL and still complete G1–G14, impact assessment and an attributable decision. It is not an alias for an unrelated FE entry, and a review issue by itself is not promotion evidence.

## Artifacts

- `promotion-gates.json` defines the 14 evidence gates and proportional thresholds.
- `promotion-candidate.schema.json` defines the evidence envelope for a promotion candidate.
- `promotion-decision.schema.json` defines separately attributable accepted, deferred or rejected decisions.
- `TEMPLATE.md` is the human-readable preparation template.
- `candidates/` stores real promotion candidates when they exist.
- `decisions/` stores decisions that reference those candidates.

## Closure rule

A normative target cannot be accepted unless every promotion gate is satisfied, a matching accepted decision exists, the release impact is `release-required`, and a target version is identified. Research evidence may therefore justify more research, guidance, patterns or review without acquiring normative authority.

For the **v0.10.0 Candidate** decision, policy 1.1 permits the independent implementation, independent evaluation and interoperability evidence to remain explicitly **unverified**. G5 still needs bounded repository-authored implementation evidence and G6 still needs an interoperability impact assessment; neither may be recorded as independent proof. All fourteen gates, public review, compatibility and affected-party dispositions, the separately attributable decision and release verification remain necessary. An accepted v0.10.0 decision must identify these three evidence states and its limitations in `evidenceDisposition`; `established` is a claim needing supporting evidence, never a default inferred from an empty gap list. The [v1.0.0 exit criteria](../../docs/candidate-stability-policy.md) still require two accepted independent implementation reports. A subsequent contradiction reopens the relevant conclusion.
