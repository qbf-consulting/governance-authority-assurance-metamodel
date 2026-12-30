---
title: "Specification Publication and Reading Guide"
permalink: /specification/publication/
parent: Specification & Profiles
nav_order: 5
artifact_type: "Publication guide"
normative_status: "Informative"
---
# Specification Publication and Reading Guide

{% include gaam-meta.html %}

This guide identifies v0.10.0 as the current Candidate normative edition and distribution. It does not introduce normative requirements. The frozen v0.9.0 edition and v0.9.5 portable kit retain their historical meanings.

## Canonical reading surface

The [v0.10.0 specification](../v0.10.0/specification.md) is the current normative source. Its [schemas](../v0.10.0/schemas/), [profiles](../v0.10.0/profiles/) and [vocabularies](../v0.10.0/vocabularies/) define the new versioned contract. The [current edition pointer](current-specification.md) records the active edition. The frozen [v0.9.0 specification](../specification/governance-authority-assurance-metamodel.md) remains at its original permalink; its identifier and evidence meanings are not reinterpreted.

The Markdown normative source is rendered through Jekyll. The generated plain text derives from `release.json.normativeSpecification`; neither rendering is independently edited. Schema `$id` is an identifier, not proof of live retrieval or publisher authority. Historical resolution uses [checksum-pinned bytes](schema-resolution.md).

## Version identity and precedence

| Dimension | Active value | Meaning |
| --- | --- | --- |
| `version`, `normativeVersion`, `candidateBaseline` | 0.10.0 | Current Candidate distribution and baseline; legacy fields remain compatible with their release identity meaning. |
| `specificationEdition`, `semanticBaseline`, `canonicalArtifactVersion` | 0.10.0 | Printed normative edition, revised semantics and versioned artifact namespace. |
| Historical edition / kit | 0.9.0 / 0.9.5 | Frozen normative semantics and separately versioned implementation tooling; no automatic migration. |

For the current edition, the normative text defines semantics, JSON Schemas define artifact structure in their declared scope, vocabularies govern controlled values, and profiles compose conformance targets. A schema-valid input does not override textual policy or create a permit. Tests and generated reports provide bounded evidence; they cannot independently authorize, accept a conformance claim, or establish deployment behavior. If representations conflict, follow the normative specification's precedence rules and treat the mismatch as a publication defect.

A future distribution-only release may advance its patch number without creating a new edition. A normative change requires a new document, explicit semantic and identifier disposition, migration mapping and governed acceptance. New normative editions must align distribution and normative versions on first publication (`normativeChange: true`).

**Canonical citation:** “GAAM Candidate Specification edition v0.10.0,” with selected profile(s), requirement identifiers, evidence and independently stated implementation or assessment context. The [migration guide](../candidate/v0.10.0/migration.md) and [requirement crosswalk](../candidate/v0.10.0/requirement-migration.json) distinguish retained, revised and added IDs.

## Historical citation

Cite the frozen v0.9.0 source by full heading and stable requirement ID. Its two headings numbered 18 remain an editorial numbering defect; their positions alone do not establish a new requirement. Historical reports and conformance kit results are not v0.10.0 evidence.

## Publication integrity

For a new edition, validate exact source-to-schema parity, generation of the plain-text representation, strict Jekyll build, internal links, hosted source bytes and retained historical schema resolution. The release tag and published assets must identify the same accepted source head. Until the release and Pages deployment are observed, repository checks establish only source preparation.

## Plain-text publication

`scripts/generate_plaintext_spec.py` produces a deterministic UTF-8 text representation from `release.json.normativeSpecification`. It removes Jekyll front matter, Liquid presentation includes and Markdown emphasis while preserving headings, prose, lists, tables, code examples, requirement identifiers and link destinations.

The output filename uses `release.json.semanticBaseline` to identify the normative text rendered. `release.json.specificationEdition` identifies the authoritative normative document edition:

```text
dist/gaam-specification-v<semanticBaseline>.txt
```

Generate it locally with:

```bash
python scripts/generate_plaintext_spec.py
```

The renderer intentionally does not reproduce RFC pagination, page headers or boilerplate. The purpose is presentation-neutral publication, archival use, diffing and low-dependency consumption.

If any generated representation diverges from the tagged normative source, the tagged normative source governs and the divergence is a publication defect.

### Release boundary

Plain-text publication is prospective. Historical GitHub Releases are not retrofitted. For a newly created GAAM release, the release workflow generates and attaches the text representation with the existing reproducible distribution and validation evidence. A workflow run against an already-existing release does not add this artifact retroactively.

## Print and archival use

The GitHub Pages rendering includes print-oriented styling so the authoritative HTML reading surface can be printed or saved as PDF without maintaining a second editable specification. A printed or saved copy is a derivative snapshot and should be identified by GAAM version and retrieval date when cited.

The generated plain-text representation is also a derivative publication snapshot. Its filename version denotes the semantic artifact baseline it renders; current normative release status is declared separately in `release.json` and repository publication metadata.

## Change control

Publication-only changes MUST NOT silently alter normative semantics. Normative changes continue to follow GAAM candidate change control, versioning and release governance.
