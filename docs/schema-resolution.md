---
title: "Schema Identifier Resolution Boundary"
artifact_type: "Informative publication and compatibility guide"
normative_status: "Informative"
nav_exclude: true
---
# Schema Identifier Resolution Boundary

The retained v0.9.0 schema `$id` identifiers use the historical personal GitHub Pages namespace. These strings are frozen under GAAM candidate change control. An adversarial review on 2026-11-03 reported that the historical host returned 404 while the sanctioned QBF mirrors responded successfully. Repository-local validation cannot prove current external availability or future maintenance.

The machine-readable [resolver map](schema-resolver-map.json) records an **informative** prefix mapping from historical IDs to the release-controlled QBF Pages mirror. This map does not redefine the frozen `$id`, assert a normative alias, or imply that consumers must fetch remote schemas. Consumers should use version-pinned, locally verified schema bytes or an explicitly configured resolver and should verify remote content where dereferencing is required.

Run `python scripts/audit_schema_resolution.py` to check that the catalog, schema bytes and release metadata agree locally. The deployed-site canonical-publication verifier remains responsible for network-based mirror verification. Neither test proves control of the historical personal namespace. A permanent redirect or byte-identical hosted publication would require a separately authorized action under that namespace. Future candidate IDs should use an organization-controlled, stable URL without modifying legacy identifiers.

This is a documented **residual publication risk**, not a completed fix for the historical host's reachability.

## Proposed v0.10.0 identifier boundary

The incomplete candidate schemas use distinct identifiers under `https://qbfconsulting.digital/governance-authority-assurance-metamodel/candidate/v0.10.0/schemas/`. The candidate validator checks exact file-name identity and the complete thirteen-family inventory; it does not establish public dereference, publisher authenticity or a normative alias for v0.9.0 IDs. The first release must publish resolvable final identifiers under an organization-controlled namespace, verify their bytes and retain the historical resolver map for old claims. The widespread `urn:gaam:` identifiers remain an unresolved unregistered-namespace migration question; new identifiers must not be minted on the assumption that it is registered. The release metadata's historical `normativeVersion` value remains 0.9.5 while `specificationEdition` is 0.9.0; the v0.10.0 release contract must expose the edition and distribution separately, with an explicit compatibility migration for existing consumers.
