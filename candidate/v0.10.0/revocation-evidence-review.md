---
title: "GAAM v0.10.0 revocation evidence review"
nav_exclude: true
artifact_type: "Author-side requirement evidence review"
normative_status: "Candidate; no conformance disposition"
---
# GAAM v0.10.0 revocation evidence review

This reviews GAAM-DEL-015 and GAAM-LIFE-006 against the candidate draft and the three real example CLIs. The assessed subject is an unauthenticated comparison of supplied artifacts, not a governed enforcement point. See [the migration note](migration.md) for the breaking revocation semantics. Historical 0.9 artifacts retain their interpretation.

| Requirement | Observed consumer behavior and judgment | Remaining evidence |
|---|---|---|
| GAAM-DEL-015 | With an active parent, the single-hop comparator returns structural consistency for `immediate`, `explicit-review` and `bounded-delay` propagation. After supplying a revoked parent while the child record still says `active`, all three return `INACTIVE_AUTHORITY`. A delegation extension asserting an exception cannot change that result. **Partial gate; unresolved.** An active parent is not evidence of a pending review, and the comparator neither authenticates a revocation event nor checks a descendant graph, a review state or a GAAM-CONF-005 exception. | Source-bound parent change and propagation to actual descendants; an effect attempted while review is pending must be suspended unless a duly authorised, bounded and justified exception is checked by the enforcement point. Include delayed and out-of-order propagation and exception expiry. |
| GAAM-LIFE-006 | The unenforced-decision comparator rejects a supplied revoked parent with `AUTHORITY_NO_LONGER_ACTIVE`, despite the earlier `permit` receipt. An extension claiming a review exception cannot override this gate. The separate effect-binding comparator remains positive because it sees neither current parent state nor a review result. **Partial gate; unresolved.** | A governed enforcement point that re-evaluates authenticated current state after the decision, refuses the old receipt following revocation and requires a fresh decision before effect. Verify status freshness, race/order across the boundary, and downstream absence of the effect. |

Reproduce with `python -m pytest -q tests/test_v010_composed_consumer_boundary.py tests/test_v010_authority_path.py tests/test_v010_unenforced_decision.py` and `python scripts/validate.py`. The positive-looking result from effect matching is a credible false success if composed as authorization; none of these CLIs is such a service. The case does not show that `explicit-review` can continue operation on a review request. The specification requires a recorded exception for that distinct case, but no exception-authentication or decision-to-effect consumer exists here. Both IDs remain `not-established` in traceability and `unresolved` in the 129-ID triage; this author-side review does not close either requirement or promotion gate.
