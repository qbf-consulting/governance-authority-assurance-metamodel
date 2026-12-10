---
title: "GAAM v0.9.0 Edition Errata and Known Limits"
artifact_type: "Informative publication errata"
normative_status: "Informative"
nav_exclude: true
---
# GAAM v0.9.0 Edition Errata and Known Limits

This page accompanies the frozen v0.9.0 normative edition in the v0.9.5 distribution. It does not alter the specification, the reviewed content digest, profile obligations, or canonical schema identifiers. The [2026-12-10 domain review](domain-review-2026-12-10.md) and [tracking issue #135](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/issues/135) carry the complete finding inventory. The review is input to change control; its proposed fixes are not approved normative text.

| Area | Current interpretation and limitation |
|---|---|
| Profile page counts (R03) | The manifests determine requirement mappings. The five page counts are inaccurate: Foundation **39** printed / **36** mapped; Agentic **54/51**; High-Impact **30/22**; Machine-Actionable Governance **29/26**; Runtime Governance **24/21**. Use the manifests when interpreting existing claims. Updating frozen page bytes or mappings requires a governed new edition/profile version and historical-baseline preservation. |
| Profile coverage (R01, R02) | 66 of 190 requirement IDs are in no profile manifest; Trust Graph and Machine-Actionable Governance omit their own GRAPH and MAG families. A full-profile claim against an existing manifest does not establish satisfaction of those unmapped obligations. A new mapping would change claim scope and requires a versioned profile and migration decision. |
| Consequential effects (R26) | The edition uses the term without an operational classification floor. A system cannot infer that its own classification of all effects as non-consequential resolves the substantive question. A binding floor requires a governed normative change. |
| Scope, receipts, claims and time (R12, R13, R23) | Canonical v0.9.0 schemas do not encode every substantive condition in the normative text. Schema validity alone cannot establish attenuation, receipt authenticity, trusted freshness, or runtime authorization. Experimental v0.10.0 fields are opt-in and do not modify the canonical baseline. |
| Portable test kit (R15, R17) | Current tooling requires a working RFC 3339 date-time checker and rejects omitted v1 evidence/status flags. A positive v1 result still combines caller-supplied assertions; it does not independently compute freshness, digest integrity, or enforcement. The v2 raw-authority suite has deliberately narrower scope. |

Use the [candidate stability policy](candidate-stability-policy.md) for any revised edition, schema or profile. The [November adversarial disposition](adversarial-review-disposition-2026-11.md) retains its separate finding statuses; neither review is a conformance or independent assessment certificate.
