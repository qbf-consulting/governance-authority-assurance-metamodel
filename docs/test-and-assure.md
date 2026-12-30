---
title: "Test & Assure"
permalink: /test-and-assure/
nav_order: 5
has_children: true
artifact_type: "Reader journey"
normative_status: "Mixed; see child artifacts"
---
# Test & Assure

Start with the **claim and its edition**, then ask what was actually observed. GAAM's repository tests establish source and selected reference behavior; they do not attest a deployed decision or independent conformance.

| Question | Evidence to inspect |
|---|---|
| What does v0.10 require? | [Normative specification](../v0.10.0/specification.md), [profile contract](../candidate/v0.10.0/profile-contract.md) and [requirement mapping](../candidate/v0.10.0/requirement-migration.json). |
| What has the repository tested? | [Candidate requirement traceability](../candidate/v0.10.0/requirement-traceability.json), [consumer qualification](../candidate/v0.10.0/consumer-qualification.md) and the current [validation report](../VALIDATION_REPORT.md). A linked test is not full requirement verification. |
| What remains unverified? | [Evidence-gap triage](../candidate/v0.10.0/evidence-triage.md), [Candidate readiness](candidate-readiness.md), [threat model](../threat-model/) and [post-release evidence issue](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/issues/253). |
| How is an implementation assessed? | [Implementation reports](../implementation-reports/) and the declared subject, environment, observations, assessor and decision evidence. The existing portable kit/readiness acceptance is v0.9-only. |

## Evidence reading order

1. Select the edition, profile target and applicable `GAAM-...` IDs in the normative source. For v0.9 history, use its [separate specification](../specification/) and [traceability matrix](../matrices/requirement-assurance-traceability.csv).
2. Identify the actual consumer or controlled artifact, source revision, configuration, assessment time and authority source. Reproduce positive, negative and boundary cases, including stale, forged, contradictory and repeated-use inputs where applicable.
3. Compare the observed decision, enforced effect, receipt and affected-party route. A structural `true` is not a permit; a reference adapter PASS is not independent implementation evidence.
4. Record missing, indeterminate, failed and out-of-scope evidence separately. Keep exceptions and independence disclosures visible in the report and its attributable review decision.

[Conformance and assurance guidance](../conformance/) explains claim levels. [Security review](../governance/reviews/) and [threat cases](../threat-model/) remain separate from evidence of operational control effectiveness.
