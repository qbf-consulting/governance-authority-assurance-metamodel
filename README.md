# Governance, Authority and Assurance Metamodel

[![Version](https://img.shields.io/badge/version-0.10.0-blue.svg)](VERSION)
[![Status](https://img.shields.io/badge/status-normative%20candidate-purple.svg)](releases/v0.10.0.md)
[![Validation](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/actions/workflows/validate.yml/badge.svg)](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/actions/workflows/validate.yml)

GAAM specifies how digital and agentic systems represent **authority, delegation, revocation, evidence, assurance, trust decisions, effects, accountability, appeal and remedy**, and how implementations can evaluate and evidence enforcement of these concepts. It treats governance as an executable system property rather than a document-only control layer.

**Author and maintainer:** Sankarshan Mukhopadhyay, QBF Consulting LLP — `sankarshan@qbfconsulting.digital`  
**Project stewardship:** QBF Consulting LLP  
**Canonical repository:** https://github.com/qbf-consulting/governance-authority-assurance-metamodel

**GAAM v0.10.0 is the Candidate normative edition and distribution.** The [versioned specification](v0.10.0/specification.md), sixteen schemas, eight profiles and seven vocabularies form the new contract. The frozen v0.9.0 edition and v0.9.5 distribution retain their historical meaning; neither old claims nor reports migrate automatically. The portable kit and its readiness path remain **v0.9.0-only**. The seven v0.10 first-party CLIs provide partial structural checks, not authorization, report acceptance, certification or independent interoperability.

See [known v0.9.0 edition discrepancies and limits](docs/errata-0.9.0.md) before interpreting profile counts or claiming full requirement coverage.

Read the [current normative edition and distribution pointer](docs/current-specification.md) and [version identity guide](docs/specification-publication.md) for the authoritative edition, distribution and citation boundaries.

Repository-owned maturity, lifecycle, authority boundaries, validation commands and known limitations are declared in [`PROJECT-STATUS.yaml`](PROJECT-STATUS.yaml). This declaration is the status source consumed by portfolio governance and does not expand GAAM's normative scope.

> **Identifier continuity:** GAAM v0.9.0 contains frozen canonical schema identifiers issued before stewardship moved to QBF Consulting LLP. Those historical identifiers are not silently rewritten by the repository transfer. Current project publication, repository metadata and new citation material use the QBF Consulting project home.

## First result: test delegation

Run the [v0.10 adopter walkthrough](candidate/v0.10.0/adopter-walkthrough.md) for bounded positive and negative checks of the new Candidate contract. The [five-minute v0.9 kit quickstart](docs/implementer-quickstart.md) remains useful for historical vectors; neither exercise is independent implementation evidence.

## Start here

- [Normative specification v0.10.0](v0.10.0/specification.md)
- [Versioned profiles and schemas](v0.10.0/profiles/foundation-profile.md)
- [Specification publication and reading guide](docs/specification-publication.md) — source authority, generated formats and archival/plain-text publication
- [Architecture overview](docs/architecture-overview.md) — GAAM theory, governance-to-effect lifecycle and authority limits
- [Implementation guide](docs/implementation-guide.md)
- [Pilot GAAM: zero to an evidence-bearing pilot](pilots/index.md) — participant guide, gated checklist, internal dry run and external evidence boundary
- [Basic Governed Decision walkthrough](examples/basic-governed-decision/walkthrough.md) — concrete artifacts, negative path and enforcement boundary
- [Conformance and assurance guide](docs/conformance-guide.md)
- [Historical v0.9 profiles](profiles/index.md)
- [Historical v0.9 schemas](schemas/index.md)
- [Threat model](threat-model/README.md)
- [Candidate stability policy](docs/candidate-stability-policy.md)
- [Candidate readiness dashboard](docs/candidate-readiness.md) — distinguishes specification Stable eligibility, external evidence maturity and v1.0.0 release conditions
- [Requirement evidence coverage](docs/requirement-evidence-coverage.md) — interpret testability and linked evidence without treating check counts as coverage
- [Implementation reports](implementation-reports/README.md) — human and machine-readable evidence workflow
- [Portable v0.9 conformance kit](conformance-kit/README.md) — historical external validator, adapter protocol and starter package
- [Migration to v0.10.0](candidate/v0.10.0/migration.md)
- [Migration from v0.5.0](docs/migration-v0.5.0-to-v0.9.0.md)
- [v0.10.0 release notes](releases/v0.10.0.md)
- [Citation metadata](CITATION.cff)

## Validate

```bash
python -m pip install -r requirements-dev.txt
python scripts/validate.py
python scripts/gaam.py validate-package conformance-kit/starter
python scripts/generate_plaintext_spec.py
```

The validator generates `validation/validation-report.json`, `VALIDATION_REPORT.md`, requirement coverage, threat traceability and package checksums from the current checkout. Generated report and package files are deliberately not tracked as static source: CI uploads run-specific evidence, while the Pages workflow regenerates the HTML report before publication. Reproduce a claim against the corresponding commit and workflow run, not an old checked-in PASS count. A passing run means the repository satisfies its publication, structural and included behavioural checks. It does not create an L4 independent-assessment claim.

## Release progression

| Version | Status |
|---|---|
| v0.1.0 | Initial Public Draft |
| v0.5.0 | Feature Complete Draft |
| v0.9.0 | Original Candidate semantic and canonical-artifact baseline |
| v0.9.1 | Candidate implementation-enablement maintenance release; v0.9.0 semantics retained |
| v0.9.2 | Ecosystem validation evidence, preserving v0.9.0 semantics |
| **v0.9.5** | **Historical Candidate distribution and test-suite maintenance release; v0.9.0 semantics and canonical identifiers retained** |
| **v0.10.0** | **Candidate normative edition and matching source distribution; historical v0.9 portable kit remains separate** |
| v1.0.0 | Stable Initial Release, subject to candidate exit criteria |

## Source relationship

GAAM is an independent specification. The [Trust Systems Meta-Model](https://github.com/qbf-consulting/trust-systems-meta-model) informed selected semantic analysis, documented in the [TSMM adoption crosswalk](mappings/tsmm-v0.22.0-adoption-crosswalk.md), without creating a normative dependency.

## License

Specification and documentation are CC BY 4.0; code, schemas and executable tests are Apache-2.0. See the [licence allocation](LICENSE), [notice](NOTICE.md) and [attributions](ATTRIBUTIONS.md).

### Evidence-gated evolution

Future-evolution research remains outside v0.10.0 conformance. Any later research-to-normative transition is governed through machine-readable promotion candidates, fourteen evidence gates and separately attributable promotion decisions under `governance/promotion/`.
