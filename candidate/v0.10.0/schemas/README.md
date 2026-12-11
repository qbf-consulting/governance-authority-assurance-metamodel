# Proposed v0.10.0 schema slice

These incomplete schemas derive from the informative `experimental/v0.10.0` extensions and have distinct candidate `$id` values. They do not replace `schemas/` or create a claimable normative edition.

Delegation requires a principal, structured effect scope, and an effective end or termination condition. Active delegation requires acceptance and an accountable party. Bounded propagation carries a maximum delay. Exact scope intersection, parent status, effective intervals and agent state binding still require a governed evaluator; an opaque `delegatedScope` remains for migration but cannot establish attenuation.

Receipts represent an effect, actor, principal, policy version, reason codes, evidence, assurance, integrity statement and status observations. An admitting outcome additionally requires an effect digest, validity end, use count and nonce. `permit-with-conditions` requires nonempty conditions. **JSON Schema does not check a digest, authenticate its issuer, compare times, atomically count uses, or prevent replay.** An in-package digest alone is never proof of authenticity.

`python -m pytest tests/test_v010_schema_draft.py -q` includes negative structural cases and a deliberate tampering counterexample that remains schema-valid. Schema success does not satisfy proposed RUN-010/011 or DEL-003. The remaining schemas, migration of examples, live validation and conformance vectors are release gates.
