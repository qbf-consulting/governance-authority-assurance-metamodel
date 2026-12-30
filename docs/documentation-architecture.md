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

The [home page](../index.md) sends readers to four tasks: understand, specify, implement and assess. [Start Here](start-here.md) adds a guided route, while [Project & Evolution](project-and-evolution.md) holds governance and release history. These journey pages are navigation, not additional normative sources.

| Layer | Authority and reader path |
|---|---|
| Normative contract | [v0.10.0 specification](../v0.10.0/specification.md) and versioned [profiles](../v0.10.0/profiles/foundation-profile.md), [schemas](../v0.10.0/schemas/authority.schema.json) and [vocabularies](../v0.10.0/vocabularies/decision-outcomes.json). Text governs substantive meaning; machine artifacts govern their declared structure and values. |
| Guidance | [Architecture](architecture-overview.md), [implementation route](implement.md) and examples help readers apply the contract; they cannot add requirements or certify effects. |
| Evidence and decisions | [Test & Assure](test-and-assure.md), [Candidate readiness](candidate-readiness.md), [implementation reports](../implementation-reports/) and [release history](../releases/) identify observations, gaps and attributable judgments. |
| Historical | Frozen [v0.9.0 specification](../specification/) and [v0.9.5 kit](../conformance-kit/) retain their edition-specific semantics. They do not validate a v0.10 claim. |

The [publication guide](specification-publication.md) defines edition and distribution identity. [Migration guidance](../candidate/v0.10.0/migration.md) explains the breaking v0.9-to-v0.10 boundary. The route manifest `_data/learning_paths.json` is checked by `scripts/validate_learning_paths.py`; guided paths do not override the current normative source.
