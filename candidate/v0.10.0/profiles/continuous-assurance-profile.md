---
title: "Continuous Assurance Profile"
permalink: /candidate/v0.10.0/profiles/continuous-assurance/
nav_exclude: true
normative_status: "Candidate, not yet published as current"
---
# Continuous Assurance Profile

**Version:** 0.10.0  
**Status:** Candidate Specification

## Purpose

This profile defines the GAAM requirements for **continuous assurance** conformance targets. It is a conformance package rather than a descriptive label.

## Applicability and targets

- `assurance-service`
- `governed-system`

## Dependencies

- [Foundation Profile](foundation-profile.md)

## Normative requirement mapping

The versioned v0.10.0 machine-readable manifest is authoritative for the profile mapping: [`manifests/continuous-assurance.json`](manifests/continuous-assurance.json).

This profile maps **21 normative requirements**. Implementations SHALL satisfy every mapped requirement unless a future profile version declares a specific permitted exclusion.

## Required artifacts

- Conformance claim identifying GAAM v0.10.0 and this profile version.
- Requirement traceability evidence.
- Reproducible validation results.
- Governance artifacts applicable to the conformance target.

## Required tests

- Profile manifest schema validation.
- Dependency closure.
- Normative requirement identifier validity.
- Applicable schema and governance-invariant tests.

## Claim limitations

A structurally valid artifact set does not by itself establish operational trustworthiness. Partial implementation MUST NOT be represented as full profile conformance.
