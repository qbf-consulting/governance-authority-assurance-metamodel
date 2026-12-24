---
title: "Promotion Candidate Template"
nav_exclude: true
artifact_type: "Governance template"
normative_status: "Repository governance"
---
# Promotion Candidate Template

Use this template before creating a machine-readable candidate in `governance/promotion/candidates/`.

## Candidate identity

- Enhancement ID:
- Or source review issue URL (for the edition-wide #135 correction; choose exactly one source):
- Target class:
- Current lifecycle state:
- Proposed release impact:

## Problem and current GAAM insufficiency

Describe the concrete problem, what current GAAM already covers, and the evidence demonstrating any remaining insufficiency.

## Lower-impact remedies considered

Document why clarification, implementation guidance, an informative pattern, behavioural tests or continued experimentation are insufficient before proposing normative change.

## Implementation evidence

List implementations, fixtures, exchanges, behavioural vectors and independent reports that support the proposal.

## Impact assessment

- Requirements affected:
- Profiles affected:
- Schemas affected:
- Vocabularies affected:
- Authority/delegation effect:
- Revocation/supersession effect:
- Privacy/security/affected-party effect:
- Threat-model effect:
- Interoperability effect:
- Compatibility/migration effect:
- Conformance tests:

## Promotion gates

Record G1-G14 from `promotion-gates.json` with evidence and rationale. A normative candidate cannot be accepted with an unsatisfied gate.

## Decision authority

Identify the authority permitted to admit, defer, reject or approve the candidate and the scope of that authority.
