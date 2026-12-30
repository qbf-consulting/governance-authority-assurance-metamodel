# Governance, Authority and Assurance Metamodel (GAAM)

[![Version](https://img.shields.io/badge/version-0.10.0-blue.svg)](VERSION) [![Status](https://img.shields.io/badge/status-Candidate-purple.svg)](releases/v0.10.0.md) [![Validation](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/actions/workflows/validate.yml/badge.svg)](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/actions/workflows/validate.yml)

GAAM defines how governed digital and agentic systems represent authority, bounded delegation, decisions, effects, evidence, assurance, accountability and remedy. It provides a protocol-neutral specification and versioned artifacts for designing and assessing those systems.

**v0.10.0 is the current Candidate normative edition and matching release.** [Read the published specification](https://qbfconsulting.digital/governance-authority-assurance-metamodel/specification/gaam-v0.10.0/) or use the paths below.

| I want to… | Start with |
|---|---|
| Understand the model | [Architecture overview](docs/architecture-overview.md) |
| Read or cite the contract | [v0.10.0 specification](v0.10.0/specification.md) and [profile guide](docs/specification-and-profiles.md) |
| Try a bounded implementation exercise | [v0.10.0 adopter walkthrough](candidate/v0.10.0/adopter-walkthrough.md) |
| Evaluate evidence and limits | [Test & Assure](docs/test-and-assure.md) and [Candidate readiness](docs/candidate-readiness.md) |
| Move from v0.9 | [Migration guide](candidate/v0.10.0/migration.md) and [historical schema resolution](docs/schema-resolution.md) |

The seven first-party v0.10 CLIs perform **partial structural checks**. A positive result is not authorization, report acceptance, certification or independent implementation evidence. The portable kit and its readiness path remain **v0.9.0-only**; earlier claims and schema identifiers keep their historical meaning. [Issue #253](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/issues/253) tracks the post-release adopter evidence path.

## Validate this checkout

```bash
python -m pip install -r requirements-dev.txt
python scripts/validate.py
python -m pytest tests -q
```

Repository validation checks source consistency and included behavior; it does not establish deployed enforcement. See the [documentation site](https://qbfconsulting.digital/governance-authority-assurance-metamodel/), [v0.10.0 release notes](releases/v0.10.0.md), [project status](PROJECT-STATUS.yaml) and [contribution guide](CONTRIBUTING.md) for detail.

**Author and maintainer:** Sankarshan Mukhopadhyay; **steward:** QBF Consulting LLP. Specification and documentation are CC BY 4.0; code, schemas and executable tests are Apache-2.0. See [licence allocation](LICENSE), [notice](NOTICE.md) and [attributions](ATTRIBUTIONS.md).
