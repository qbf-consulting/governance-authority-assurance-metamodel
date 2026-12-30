---
title: "Candidate v0.10.0 adopter walkthrough"
nav_exclude: true
artifact_type: "Informative adopter exercise"
normative_status: "Candidate structural examples"
---
# Candidate v0.10.0 adopter walkthrough

GAAM publishes a metamodel and requirements, versioned profiles, schemas and vocabularies, assessment formats, and narrow executable examples. It does **not** provide a policy decision service, enforcement point or certification. This walkthrough runs candidate examples from the repository root; it does not migrate a v0.9.0 claim. The [published normative source](../../v0.10.0/specification.md) is distinct from these candidate test inputs. See the [historical kit quickstart](../../docs/implementer-quickstart.md) for the released v0.9.5 tooling and v0.9.0 normative baseline.

| Role of code | Adopter use | Result does not establish |
|---|---|---|
| [Profiles and manifests](profiles/manifests/) | Select the target and enumerate mapped requirements, including dependencies and conditional duties. | Applicability or satisfaction for your subject. |
| [Schemas](schemas/), [vocabularies](vocabularies/) and [examples](examples/) | Model and structurally validate authority, delegation, decision, receipt and evidence artifacts with candidate identifiers. | An authentic issuer, current status or legitimate policy. |
| Candidate CLIs below | Compare supplied artifacts on deliberately limited inputs and reproduce negative boundaries. | Authorization, replay prevention, independent conformance or enforcement. |
| [Conformance kit](../../conformance-kit/README.md) and [reporting](../../implementation-reports/README.md) | Exercise your own adapter against the **historical v0.9** vectors and package scoped evidence. | A v0.10 assessment: the v0.9 kit/report pipeline does not assert v0.10 coverage. |
| Maintainer scripts (`scripts/validate.py`, staging and generators) | Reproduce repository contract consistency and release preflight. | Adopter runtime checks or authoritative published v0.10 bytes. |

## Follow one bounded case

1. Consider the [Delegated Authority](profiles/delegated-authority-profile.md) profile for the **authority or delegation service** behind an agent payment proposal; an agent target has its own profile and dependencies. The target and dependency rules are in the [profile contract](profile-contract.md). Inspect the [authority/delegation path](examples/authority-path.json), [unenforced receipt](examples/unenforced-decision.json) and [effect projection](examples/effect-binding.json). These are **distinct synthetic vectors**, not one issued decision chain; do not combine their positive results into admission.
2. From a checkout with `python -m pip install -r requirements-dev.txt`, run the four candidate observations below. The commands do not write to the examples.

```bash
python candidate/v0.10.0/check_effect_binding.py < candidate/v0.10.0/examples/effect-binding.json
python -c 'import json; p=json.load(open("candidate/v0.10.0/examples/effect-binding.json")); p["requestedEffect"]["parameters"]["amount"]="501"; print(json.dumps(p))' | python candidate/v0.10.0/check_effect_binding.py
python candidate/v0.10.0/check_unenforced_decision.py < candidate/v0.10.0/examples/unenforced-decision.json
python -c 'import json; p=json.load(open("candidate/v0.10.0/examples/unenforced-decision.json")); p["currentAuthority"]["status"]="revoked"; print(json.dumps(p))' | python candidate/v0.10.0/check_unenforced_decision.py
```

The first and third commands return `true` with `assessmentState` beginning `unverified-`; the altered effect returns `EFFECT_DIGEST_MISMATCH`, and the supplied revoked authority returns `AUTHORITY_NO_LONGER_ACTIVE`. Reproduce the composed replay and forged-source limits through the **actual CLI entry points**:

```bash
python -m pytest -q tests/test_v010_composed_consumer_boundary.py tests/test_v010_effect_binding.py tests/test_v010_unenforced_decision.py tests/test_v010_claim_links.py
```

The composed regression invokes three CLIs twice with a single-use receipt and gets positive structural observations on both attempts. A separately supplied revoked parent blocks the receipt check but does not change the other inputs; the claim tests show that a fabricated evidence pointer can still appear structurally consistent. `true`, `pass` and a receipt's `permit` token in these examples are **not** an enforcement verdict or a conformance claim. A negative comparator result is evidence that *this input* was rejected by *this partial check*, not proof that a deployed system would stop the effect.

3. In your implementation, establish a governed authority source and policy, authenticated current status, scope and effective time, a decision point, enforcement point, condition/restriction handling, receipt issuer/integrity verification and atomic use consumption. Exercise the same negative cases against that **actual consumer** and record what happened downstream. For affected persons, test disclosure, explanation and review routes rather than inferring delivery from receipt fields.
4. Report the exact target, framework revision, GAAM edition, profiles, environment, claims and test observations. Use an [implementation report](schemas/implementation-report.schema.json) only as a candidate reporting format because there is no v0.10 report acceptance path. Keep source provenance, status, missing evidence and independent assessment distinct. An external implementation may adapt the [portable kit](../../conformance-kit/README.md) for the historical v0.9 vectors; its PASS is agreement with selected vectors, not certification.

**Publication boundary:** The candidate schema URLs remain draft identifiers; published v0.10 schemas use the versioned release namespace. A `gaam:profile:*:0.10.0` token alone is no evidence of a conforming target. Existing 0.9 artifacts and claims retain their historical interpretation. [Migration guidance](migration.md) identifies breaking semantics and retained-ID changes; [issue #135](https://github.com/qbf-consulting/governance-authority-assurance-metamodel/issues/135) tracks acceptance and release gates.
