# Phase completion gate

Use this gate at **every** phase checkpoint, including repeated slices and
composite phases. `contracts/phases.json` adds the phase-specific semantic bar.

| Dimension | PASS requires | Failure outcome |
|---|---|---|
| Inputs | Existing, applicable, fresh accepted prerequisites | BLOCKED |
| Structure | Actual artifact set, metadata, required sections, stable IDs, resolving references and trace links validated | FAIL |
| Semantics | Testable criteria, internally consistent scope/design, no unresolved material ambiguity or blocking findings | FAIL or BLOCKED for missing decision |
| Evidence | Required actual checks pass against current content, with logs and fingerprints | FAIL; unavailable mandatory checks BLOCKED |
| Human | Actual native Accept for exactly the presented output set and fresh dependency snapshot | BLOCKED |

PASS is conjunctive. NOT_APPLICABLE applies only to a conditional artifact/check,
with rationale and actual reviewer acceptance. Mandatory phase acceptance and
failed mandatory checks cannot be waived. NOT_RUN is reporting, not gate success.

Before asking, show paths, hashes, summary, decisions, assumptions, risks and all
four quality dimensions. Offer native **Accept / Reject / Revise / Pause**;
Review is separate inspection followed by re-asking, not a fifth required option
or an acceptance decision.
For Accept, rehash before persisting; if bytes or dependencies changed, ask again.
Bind one approval to the whole declared phase output set, including executable
code/test paths when the phase changes them. Exclude approval files themselves.
Set state `phase_artifacts` to this nonempty output ID set; preserve prerequisite
records separately in `artifacts`. Record `phase` in each decision; the latest
decision for every current output must match the current phase even if its bytes
were accepted earlier by another phase.
Record actual response, tool-response reference, timestamp, validation and
evidence snapshots in a separate durable record. No fabricated identity claims.

Store state/approvals under `.sdlc/` using the validator-owned schemas. Preserve
history; use temporary-file + atomic replacement for current state. A changed
input invalidates downstream acceptance transitively; cycles and malformed state
block resume. Native prompts and local validators are not tamper-proof enforcement.
