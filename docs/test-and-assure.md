---
title: "Test & Assure"
permalink: /test-and-assure/
nav_order: 5
has_children: true
artifact_type: "Reader journey"
normative_status: "Mixed; see child artifacts"
---
# Test & Assure

Use this route to answer four questions: **what is required, what is tested, what evidence exists, and what remains unproven?**

- [Conformance and Assurance](../conformance/)
- [Requirement Evidence Coverage](requirement-evidence-coverage.md)
- [November 2026 Adversarial Review Disposition](adversarial-review-disposition-2026-11.md)
- [Matrices](../matrices/)
- [Threat and Misuse-Case Model](../threat-model/)
- [Implementation Reports](../implementation-reports/)
- [Assurance and Governance Tracking](assurance-and-governance-tracking.md)
- [Validation Report](../VALIDATION_REPORT.md)

## Requirement-to-evidence reading path

1. Identify the applicable `GAAM-...` requirement in the [normative specification](../specification/) and the selected [profile](../profiles/).
2. Find the requirement in the [traceability matrix](../matrices/requirement-assurance-traceability.csv). A test ID is a reference, not a verification verdict.
3. Review [requirement evidence dispositions](requirement-evidence-dispositions.md), actual fixtures and [implementation reports](../implementation-reports/). Distinguish structural checks, runtime behavior, organizational process and independent observation.
4. Record absent, stale, contradictory or out-of-scope evidence as **unestablished**, not PASS. Check negative cases, effective-time authority, revocation and external effects when applicable.

Repository validation demonstrates repeatable checks; it is not certification or independent assessment.
