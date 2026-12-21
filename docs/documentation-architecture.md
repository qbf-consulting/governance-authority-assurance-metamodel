---
layout: default
title: Documentation Architecture
permalink: /docs/documentation-architecture/
parent: Orientation
nav_order: 2
has_toc: true
grand_parent: Start Here
---
# Documentation Architecture

GAAM uses **six reader journeys** for discovery, with three distinct authority layers underneath. Journey pages are informative navigation, not alternative specifications. Existing source paths and historical permalinks remain stable.

| Reader journey | Reader outcome | Authority boundary |
|---|---|---|
| [Start Here](start-here.md) | Choose a role and first task | Informative orientation |
| [Understand GAAM](understand-gaam.md) | Understand concepts and design rationale | Informative explanation |
| [Specification & Profiles](specification-and-profiles.md) | Locate the authoritative edition, profiles, schemas and vocabularies | Normative only where the underlying artifact declares it |
| [Implement](implement.md) | Run a reproducible starter path and adopt implementation patterns | Informative guidance; deployed behavior must be assessed separately |
| [Test & Assure](test-and-assure.md) | Trace requirements to tests, risks, evidence and gaps | Evidence is not equivalent to a conformance determination |
| [Project & Evolution](project-and-evolution.md) | Understand release identity, decisions and proposed evolution | Governance records and informative proposals |

## Authority layers

1. **Explanation and navigation:** reader journeys, guides, examples and learning paths help readers find and interpret material but cannot add normative obligations.
2. **Normative reference:** the [v0.9.0 specification edition](current-specification.md), applicable [profiles](../profiles/), [schemas](../schemas/) and [vocabularies](../vocabularies/) govern within their declared scope. Normative Markdown remains authoritative for semantics; historic identifiers are retained.
3. **Evidence and lifecycle:** [conformance](../conformance/), [traceability matrices](../matrices/), [implementation reports](../implementation-reports/), [release history](../releases/) and [decisions](../decisions/) support evaluation and change control. Repository-generated evidence does not establish independent implementation assurance.

**Version identity:** distribution and tooling release **v0.9.5**, printed normative edition **v0.9.0**, semantic and canonical artifact baseline **v0.9.0**. The legacy `release.json.normativeVersion` field denotes the Candidate distribution, not the printed edition. See the [publication guide](specification-publication.md).

## Reader-path checks

- **Implementer:** [quickstart](implementer-quickstart.md) → [implementation guidance](implementation-guidance.md) → [conformance kit](../conformance-kit/README.md). A local PASS does not establish a deployed authorization decision.
- **Assessor:** [requirement coverage](requirement-evidence-coverage.md) → [traceability matrix](../matrices/requirement-assurance-traceability.csv) → [implementation reports](../implementation-reports/). A mapped test ID is not proof of complete requirement satisfaction.
- **Specification reader:** [current edition pointer](current-specification.md) → [normative specification](../specification/) → [profiles](../profiles/). Candidate v0.10.0 work is not silently promoted.

The route manifest at `_data/learning_paths.json` is validated by `scripts/validate_learning_paths.py`. A path cannot pass validation when a target disappears or a step lacks a declared outcome.

[Choose a learning path →](guided-learning.md)
