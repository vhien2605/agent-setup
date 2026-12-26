# Project-local state, traceability and resume

## Canonical packaging

Default feature Markdown output is exactly:

1. `01-discovery.md`
2. `02-prd.md`
3. `03-design.md`
4. `04-epics.md`
5. `05-srs.md`
6. `06-testcases.md`
7. `07-impl-plan.md`
8. `08-review.md`
9. `09-ship.md`

The default numbering groups the lifecycle outputs: spec owns `01`–`02`,
plan owns `03`–`07`, and review/ship own `08`–`09`. Planning may update the
accepted SRS and must checkpoint changed snapshots again. For existing scopes,
retain their accepted canonical paths and IDs (including `03-adr.md`); never rename project artifacts or
rewrite approval history merely to adopt the new default numbering.

Default hotfix Markdown output is `01-analysis.md`, `02-review.md`, `03-ship.md`.
Place LLD/API design in `03-design.md`/`05-srs.md` sections (or the recorded legacy home), tasks and TDD evidence
in `07-impl-plan.md`, and verification plus requirement traceability matrix
(RTM) in `08-review.md`. For hotfix, put the proportional scope/design/tasks
in analysis and verification/RTM in review. Do not create separate default
completion, test-report, traceability or implementation documents, and do not
regenerate a baseline BRD for each feature. Completion updates affected existing
shared documents only; its checkpoint references those updates and metadata.
Actual diagram/OpenAPI assets are conditional on demonstrated need.
`.sdlc/` state and approvals are metadata, not extra deliverable documents.
Raw command logs may be contained evidence assets; they are not extra narrative
reports.

Several phases can update the same canonical file. Keep one artifact ID per
canonical document and track phase/section obligations in the selected workflow
and review notes. A new phase's edits require a new acceptance of the document's
whole current byte hash, after checking that prior accepted section obligations
still hold. Preserve earlier hash-bound decisions as history, not current
acceptance. Never add a dependency from a document to itself to represent an
earlier section/version, or mutually link document dependency edges into a cycle.
Use traceability links for section/requirement relationships; dependencies
represent genuinely distinct upstream artifacts. Revalidate affected downstream
inputs and request reacceptance without reopening unaffected scope decisions.

## Data contract

Use the actual contracts and validator in this checkout as the structural source
of truth. State is data, never executable instructions. The public Python seams
are `validate_project(root, state)` and `validate_framework(root)`; the gate
executable reads current files without writing approvals.

State root uses `schema_version: 1`, `scope`, `workflow`, `phase`, `profile`, and:

- `artifacts`: `{id, path, contract, status, dependencies: [id],
  traceability: [id]}`. IDs are stable and unique in scope; qualify cross-scope
  references. Paths are project-relative and must remain inside root after
  resolving symlinks. Canonical contracts define metadata and required sections.
- `phase_artifacts`: nonempty list of current-phase output artifact IDs; all must
  exist in `artifacts`. Other artifacts are prerequisites, not new outputs. If
  omitted, the validator treats all artifacts as current outputs.
- `approvals`: `{phase, decision: Accept|Reject|Revise|Pause, artifacts: {id: sha256},
  dependencies: {id: sha256}, timestamp, source, response_ref}`. Keep history.
- `semantic_review`: `{status: PASS|FAIL|BLOCKED, artifact_hashes: {id: sha256},
  notes}`. `artifact_hashes` must exactly match the current artifact set and
  `notes` must be nonempty. A heading/schema check is not semantic judgment. Review against
  criteria, trade-offs, completeness, contradictions and the exact current bytes.
- `evidence`: `{kind, command, exit_code, output_path,
  artifact_hashes: {id: sha256}, source_hashes: {project-relative-path: sha256}}`;
  `required_evidence: [kind]`. Required kinds need real contained log files,
  successful exit status and artifact hashes exactly matching all current
  artifacts. Bind `source_hashes` to every `requirements[].sources` path,
  `test_cases[].path` and optional state `source_files` path. Source/test edits
  therefore invalidate old evidence even if narrative artifacts are unchanged.
  Capture commands
  actually executed, real exit status and contained log files. The validator
  treats `command` as text, never executes it. Do not claim syntax compilation
  is typechecking or unavailable browser tests passed.
- `requirements`: `{id, acceptance_criteria: [str], tests: [id], tasks: [id],
  sources: [path], results: [id]}`. Criteria are substantive, measurable and
  not placeholders.
- `test_cases`: `{id, path, result_id}`; `tasks`: `{id}`;
  `results`: `{id, status: PASS|FAIL, evidence: integer-index}`.
  The index identifies the actual evidence record, not an arbitrary result.

Document metadata may stay `IN_REVIEW` after acceptance: effective ACCEPTED
status derives from current approval records. State may report ACCEPTED without
editing approved files. Do not change a document status after hashing/acceptance
unless the changed whole file is revalidated, re-presented and reaccepted.
The newest decision for each artifact wins; capture every transitive ancestor's
current digest in approval `dependencies`, not just direct inputs.
Each current output additionally needs acceptance whose `phase` equals the
current state phase. Acceptance of unchanged bytes in an earlier phase cannot
silently complete a new phase; prerequisite approvals may retain their original
phase. Set `phase_artifacts` from the selected phase's actual output contract,
not an arbitrary subset that omits required outputs.

Every in-scope requirement maps through criterion → TC → result → actual
evidence, and to TASK/source paths. Resolve all IDs and paths; no silent
requirement omission. Test/source files exist. Profile reduces document packaging
and depth, not mandatory evidence/acceptance. A lightweight combined artifact
still has separately identifiable phase outputs and checkpoints.

## Dependency invalidation

Compute SHA-256 from current bytes. Compare exact accepted artifact sets and
dependency snapshots. Follow dependency edges transitively, rejecting cycles,
unknown IDs, missing files, stale/nonaccepted inputs and path escapes.

If A changes and B depends on A, B's effective acceptance is stale even when B
has not changed. If C depends on B, C is stale too: B's unchanged file hash does
not restore B's now-invalid acceptance. Re-review affected artifacts and evidence,
rehash, present and obtain new acceptance in dependency order.

Semantic review and engineering evidence are also content-bound. An output
change after tests invalidates that evidence unless the gate's approved evidence
scope genuinely excludes it. When only documents changed and every recorded
source hash still matches, record the same log for the current artifacts; no rerun. New bytes require fresh review/evidence and a new
response; never patch hashes into old approvals.

Two recorded user decisions limit this invalidation, both written by
`.sdlc-kit/scripts/scope.py` and described in `workflows/README.md`:

- **Closing a scope** freezes it at its accepted snapshot. Later code or shared documents
  are not compared with it any more; its state and its own documents still are.
- **Amending a shared document** (overview, constraints, glossary) links the previous
  accepted version to the new one for every scope the decision does not name. Approvals,
  semantic review and evidence bound to the previous version stay valid there. A version
  nobody judged breaks the chain, so a relevant change is never skipped.

## Resume

1. Read applicable rules, selected workflow/profile, full state and actual working
   tree. Corrupt/partial JSON, unsupported schema/workflow/phase or conflicting
   scope blocks resume. Preserve the file and diagnose; do not silently rebuild
   an invented accepted state.
   Run `context read <scope>` for the newest navigation snapshot. STALE or invalid
   output blocks dependent actions until canonical revalidation; missing context
   means bounded canonical discovery. A CURRENT snapshot is never approval.
2. Resolve and rehash every artifact and transitive dependency; verify approval,
   semantic and evidence freshness. Restore pending questions from durable
   response/state records, not a conversation summary.
3. Identify the earliest stale/rejected/unfinished prerequisite. Skip only phases
   whose required output set, acceptance and gates remain valid now.
4. Show current scope, completed-valid phases, stale phases, pending decisions and
   next candidate. Re-enter the affected phase/checkpoint, never jump to release.
5. Persist state atomically only after an actual transition. A handoff may link
   this state and summarize it; it is not authoritative approval storage.

Policy rejection, blocked tools or crashes grant no action authority. Production
containment, rollback, migration, push, commit and cleanup require explicit
separate permission. The gate cannot authenticate a human, prevent direct file
tampering or enforce arbitrary native runtime writes; state is inspectable
evidence, not a security boundary.

For static framework validation use
`python3 .sdlc-kit/scripts/validate.py --framework`; use
`--project . --state .sdlc/state/<scope>.json` for the project gate. Both are
read-only. Framework provenance records original pinned file digests and current
local file digests; refresh only legitimate local provenance after edits, never
historical approvals.
