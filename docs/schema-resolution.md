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

For a historical 0.9.0 artifact, keep its original `$id` and select the frozen local schema from the versioned catalogue. If network retrieval is necessary, configure the [resolver map](schema-resolver-map.json) to replace the historical prefix only for an exact catalogue filename, then compare the retrieved QBF mirror bytes with the pinned local schema before validation. A failed retrieval or byte comparison fails that retrieval path; it does not justify substituting a v0.10 schema or changing the old `$id`. The repository's `python scripts/verify_canonical_publication.py --remote` checks the sanctioned mirror, while `python scripts/audit_schema_resolution.py` checks the local mapping. On 28 December 2026 the remote verifier passed 13/13 mirror bytes; a direct probe of the original authority-schema `$id` still returned 404. These observations establish mirror availability at that time, not future liveness or restoration of the original host. The release decision must explicitly state whether this bounded retrieval path meets its historical-resolution criterion.

For an offline consumer, run `python scripts/resolve_historical_schema.py '<exact 0.9.0 catalogue $id>' > historical.schema.json` from a pinned checkout. The command emits the exact frozen schema bytes only after checking the catalogue, `$id` and SHA-256 entry in the [edition-specific pin set](historical-schema-pins-v0.9.0.json); unknown or candidate IDs and changed bytes fail with no schema output. The pin set replaces reliance on a generated v0.9.5 distribution checksum in a v0.10 checkout. It makes no network request and does not reinterpret the artifact as v0.10. The pins and bytes reside in the same checkout: this protects against accidental byte drift, not a malicious replacement of the whole checkout or publisher authenticity. Verify the source revision through the release provenance separately. Remote mirror availability and any live original-namespace resolution remain separate publication checks.

## v0.10.0 identifier boundary

The sixteen [versioned release schemas](../v0.10.0/schemas/) use distinct identifiers under `https://qbfconsulting.digital/governance-authority-assurance-metamodel/v0.10.0/schemas/`. The [identifier plan](../candidate/v0.10.0/identifier-plan.json) records the candidate-to-final filename mapping. Local byte and `$id` checks establish source consistency; hosted retrieval, publisher provenance and future availability require separate post-deployment verification. Candidate schema URLs are not normative aliases. Profile and vocabulary `gaam:` values are controlled local tokens, not dereferenceable URLs. Historical v0.9.0 `$id`s are unchanged and never resolved to a v0.10 schema.
