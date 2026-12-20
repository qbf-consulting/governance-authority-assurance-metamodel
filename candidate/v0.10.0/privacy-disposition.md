---
title: "GAAM v0.10.0 R25 privacy candidate disposition"
nav_exclude: true
artifact_type: "Author-side review disposition"
normative_status: "Candidate; independent review pending"
---
# GAAM v0.10.0 R25 privacy candidate disposition

The candidate adds GAAM-PRIV-003..005 and GAAM-RED-009. A deciding party must assess the *disclosed view*, including indirect linkability through effect, time and evidence references. Pairwise identifiers do not guarantee unlinkability. A declared cross-context purpose permits necessary linkage only with a recorded exception and bounded access; it is not a blanket waiver of minimisation. High-impact aggregation remains possible under GAAM-SYS-001, with purpose, retention and access declared and individual linkage justified when needed to detect or remedy harm. The affected party receives an explanation view sufficient to challenge a decision, subject to the confidentiality boundary in GAAM-RUN-006.

| Scenario | Expected disposition |
|---|---|
| An auditor receives receipts for two relying contexts using distinct person identifiers, with purpose-bound access, retention and a route to the underlying evidence; a cohort harm report exposes counts and declares its access and retention. | Potentially conformant after review of indirect linkage, purpose, records and the actual disclosure path. A schema pass alone is insufficient. |
| Two contexts disclose the same stable person identifier to an external reviewer without a recorded necessity and access scope; a harm dashboard exports individual records indefinitely; an affected party receives a generic denial with no applicable policy or review route. | Fails PRIV-003, PRIV-004 and RED-009 even if every receipt is schema-valid and its `redactions` field is populated. |
| A redacted receipt contains a hex digest but no declared committed-byte encoding, salt handling or binding to receipt integrity. | Does not establish the verification asserted by PRIV-005; require the actual construction and an authorised reveal test. |

The candidate JSON Schema still accepts globally stable identifiers and free-text redactions. It cannot determine whether a person identifier is pairwise, whether an exception is necessary, whether aggregation is de-identified, or whether an explanation was delivered. No independent reviewer attestation or privacy review outcome has been recorded in `governance/reviews/privacy-review.json`; its `not-started` state remains accurate. Implementation-specific disclosure tests, retention/access evidence and an independent assessment remain outstanding before a privacy conformance claim.

The executable candidate receipt boundary in `tests/test_v010_privacy_disclosure_boundary.py` uses two copies of the repository's receipt fixture as disclosed views for separate enforcement contexts. Both pass the candidate schema when person identifiers differ, although evidence references and the effect/time tuple coincide; both also pass with the same person identifier. The test demonstrates possible cross-context linkage and schema acceptance, not that the views were actually disclosed, that either pairwise identifier is controlled by a real context, or that a privacy control works. A release assessment still needs the actual disclosure transform, exception and access records, retention behavior, and an independent review of the linkability that remains after redaction.
