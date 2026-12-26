# Phase completion gate

Use this gate at **every** phase checkpoint, including repeated slices and
composite phases. `contracts/phases.json` adds the phase-specific semantic bar.

| Dimension | PASS requires | Failure outcome |
|---|---|---|
| Inputs | Existing, applicable, fresh accepted prerequisites | BLOCKED |
| Structure | Actual artifact set, metadata, nonempty required sections, populated tables, per-ID record fields, stable IDs and resolving references validated | FAIL |
| Semantics | Each content-profile criterion has actual section references and specific rationale; testable criteria, consistent scope/design and no material ambiguity/blocking findings | FAIL or BLOCKED for missing review/decision |
| Evidence | Required actual checks pass against current content, with logs and fingerprints | FAIL; unavailable mandatory checks BLOCKED |
| Human | Actual native Accept for exactly the presented output set and fresh dependency snapshot | BLOCKED |

PASS is conjunctive. NOT_APPLICABLE applies only to a conditional artifact/check,
with rationale and actual reviewer acceptance. Mandatory phase acceptance and
failed mandatory checks cannot be waived. NOT_RUN is reporting, not gate success.
Only an E2E or load test the user did not choose may stay NOT_RUN without blocking.
Read `contracts/content-quality.md` from the kit root. A global PASS note,
generic "reviewed" rationale or file with headings alone cannot satisfy this gate.
Drafts are assessed at their producing frontier, not silently presented as a
completed ADR/PRD/release. A stricter content standard reopens affected drafts;
preserved old approvals do not approve a rewritten artifact or the new standard.

Before asking, show paths, hashes, summary, decisions, assumptions, risks and all
four quality dimensions. Offer native **Accept / Reject / Revise / Pause**;
Review is separate inspection followed by re-asking, not a fifth required option
or an acceptance decision.
For Accept, rehash before persisting; if bytes or dependencies changed, ask again.
Bind one approval to the whole declared phase **document** output set. Executable
code, tests, config and logs (artifact contract `file`) are not presented for human
approval: they are bound by the Evidence dimension, whose entries must match the
current hash of the whole artifact set, so any change to them stales the evidence.
Never ask the user to approve a hash manifest of code; ask real decision questions
instead. Exclude approval files themselves.
Set state `phase_artifacts` to this nonempty output ID set; preserve prerequisite
records separately in `artifacts`. Record `phase` in each decision; the latest
decision for every current output must match the current phase even if its bytes
were accepted earlier by another phase.
Record actual response, tool-response reference, timestamp, validation and
evidence snapshots in a separate durable record. No fabricated identity claims.
One answer covers only the phase and documents it was asked about: never copy it into
approvals of other phases or scopes. For a changed shared document use `scope.py amend`.

Store state/approvals under `.sdlc/` using the validator-owned schemas. Preserve
history; use temporary-file + atomic replacement for current state. A changed
input invalidates downstream acceptance transitively; cycles and malformed state
block resume. Native prompts and local validators are not tamper-proof enforcement.
