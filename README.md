# Governance, Authority and Assurance Metamodel

[![Version](https://img.shields.io/badge/version-0.9.5-blue.svg)](VERSION)
[![Status](https://img.shields.io/badge/status-normative%20candidate-purple.svg)](releases/v0.9.5.md)
[![Validation](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/actions/workflows/validate.yml/badge.svg)](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/actions/workflows/validate.yml)

GAAM specifies how digital and agentic systems represent **authority, delegation, revocation, evidence, assurance, trust decisions, effects, accountability, appeal and remedy**, and how implementations can evaluate and evidence enforcement of these concepts. It treats governance as an executable system property rather than a document-only control layer.

**Author and maintainer:** Sankarshan Mukhopadhyay, QBF Consulting LLP — `sankarshan@qbfconsulting.digital`  
**Project stewardship:** QBF Consulting LLP  
**Canonical repository:** https://github.com/qbf-consulting/governance-authority-assurance-metamodel

**GAAM v0.9.5 is the current Candidate distribution/test-suite release; the authoritative normative specification edition remains v0.9.0.** No v0.9.5 normative-text edition exists. Legacy `release.json.normativeVersion` names the current Candidate **release**, not the edition printed on the normative specification. The v0.9.0 semantic text, profiles, requirements and canonical schema identifiers are retained. This release hardens vector tooling, reproducible validation, evidence interpretation and adoption documentation; separately versioned v0.10.0 schema extensions remain **experimental and informative**, not normative. Candidate status describes maturity: it does not make the current requirements non-normative, and it does not constitute certification or independent interoperability.

See [known v0.9.0 edition discrepancies and limits](docs/errata-0.9.0.md) before interpreting profile counts or claiming full requirement coverage.

Read the [current normative edition and distribution pointer](docs/current-specification.md) and [version identity guide](docs/specification-publication.md) for the authoritative edition, distribution and citation boundaries.

Repository-owned maturity, lifecycle, authority boundaries, validation commands and known limitations are declared in [`PROJECT-STATUS.yaml`](PROJECT-STATUS.yaml). This declaration is the status source consumed by portfolio governance and does not expand GAAM's normative scope.

> **Identifier continuity:** GAAM v0.9.0 contains frozen canonical schema identifiers issued before stewardship moved to QBF Consulting LLP. Those historical identifiers are not silently rewritten by the repository transfer. Current project publication, repository metadata and new citation material use the QBF Consulting project home.

## First result: test delegation

Run the [five-minute implementer quickstart](docs/implementer-quickstart.md) to see a valid delegated authority accepted and invalid amplification or revoked-parent delegation rejected using the published portable vector runner. The demonstration exercises GAAM's repository-owned reference adapter; it is not independent implementation evidence.

## Start here

- [Normative specification](specification/governance-authority-assurance-metamodel.md)
- [Specification publication and reading guide](docs/specification-publication.md) — source authority, generated formats and archival/plain-text publication
- [Architecture overview](docs/architecture-overview.md) — GAAM theory, governance-to-effect lifecycle and authority limits
- [Implementation guide](docs/implementation-guide.md)
- [Pilot GAAM: zero to an evidence-bearing pilot](pilots/index.md) — participant guide, gated checklist, internal dry run and external evidence boundary
- [Basic Governed Decision walkthrough](examples/basic-governed-decision/walkthrough.md) — concrete artifacts, negative path and enforcement boundary
- [Conformance and assurance guide](docs/conformance-guide.md)
- [Profiles](profiles/index.md)
- [Schemas](schemas/index.md)
- [Threat model](threat-model/README.md)
- [Candidate stability policy](docs/candidate-stability-policy.md)
- [Candidate readiness dashboard](docs/candidate-readiness.md) — distinguishes specification Stable eligibility, external evidence maturity and v1.0.0 release conditions
- [Requirement evidence coverage](docs/requirement-evidence-coverage.md) — interpret testability and linked evidence without treating check counts as coverage
- [Implementation reports](implementation-reports/README.md) — human and machine-readable evidence workflow
- [Portable conformance kit](conformance-kit/README.md) — external validator, adapter protocol and starter package
- [Migration from v0.5.0](docs/migration-v0.5.0-to-v0.9.0.md)
- [v0.9.5 release notes](releases/v0.9.5.md)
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
| **v0.9.5** | **Current Candidate distribution and test-suite maintenance release, including assurance hardening, adopter-integrity and gateway-evidence improvements; v0.9.0 semantics and canonical identifiers retained** |
| v1.0.0 | Stable Initial Release, subject to candidate exit criteria |

## Source relationship

GAAM is an independent specification. The [Trust Systems Meta-Model](https://github.com/qbf-consulting/trust-systems-meta-model) informed selected semantic analysis, documented in the [TSMM adoption crosswalk](mappings/tsmm-v0.22.0-adoption-crosswalk.md), without creating a normative dependency.

## License

Specification and documentation are CC BY 4.0; code, schemas and executable tests are Apache-2.0. See the [licence allocation](LICENSE), [notice](NOTICE.md) and [attributions](ATTRIBUTIONS.md).

### Evidence-gated evolution

Future-evolution research remains outside v0.9.5 conformance. Any later research-to-normative transition is governed through machine-readable promotion candidates, fourteen evidence gates and separately attributable promotion decisions under `governance/promotion/`.
