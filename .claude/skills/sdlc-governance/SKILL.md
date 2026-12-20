---
name: sdlc-governance
description: Govern SDLC phases, native artifact acceptance, traceability, stale approvals and project-local resume. Load for every sdlc workflow or checkpoint.
---

# SDLC governance

## Context and inputs

Read the selected canonical definition in `.sdlc-kit/workflows/`, its contracts,
profile, scope, applicable project rules, and `.sdlc/state/<scope>.json`.
Definitions supply the phase's concrete inputs, outputs and mandatory evidence.
Read [content quality](../../../.sdlc-kit/contracts/content-quality.md) and selected
content profiles before drafting: required record fields, tables and grounded
criterion-level review apply, not just headings. Install the kit once at project
root and reuse it; do not copy/install the library per feature or phase.
Missing scope/profile or a material decision requires a native question before
drafting. Existing artifact homes take precedence; record one canonical home.
Use [canonical packaging](../../../.sdlc-kit/references/governance-state.md): default
feature output is nine Markdown files, hotfix output three. Producing phases
may update sections of the same document; they do not each create a new file.
For `/sdlc-*`, legacy `.opencode/AGENTS.md` output/sequencing conventions do not
add parallel artifacts: `.opencode/{spec,plan,doc}`, post-code-only tester
sequencing and chat-only reviewer output remain scoped to old agents. SDLC uses
accepted canonical phase sections, RED before production code and durable review
sections; no duplicate `doc/` output. Preserve legacy instructions, agent
definitions and provider configuration without modifying them.

## Procedure

1. **Revalidate inputs.** Read [state and resume](../../../.sdlc-kit/references/governance-state.md).
   Resolve every dependency to a contained project file; rehash and check its
   current acceptance, including transitive dependencies. Malformed or stale
   prerequisites block production of a dependent accepted phase.
   At start or resume, also run `python3 .sdlc-kit/scripts/context.py read <scope>`
   (context read, newest snapshot only). Use it as navigation: STALE, invalid or
   missing context blocks dependent actions until you rehash and revalidate the
   canonical state, approvals and evidence yourself; context is never approval.
2. **Resolve decisions.** Follow [native checkpoints](../../../.sdlc-kit/references/governance-checkpoints.md).
   Research facts yourself; ask humans for decisions. Use advertised OpenCode
   `question` or Claude Code `AskUserQuestion`, never an invented universal schema.
3. **Execute one phase.** Load only its required/conditional `sdlc-core-*`
   procedures. Produce real canonical files with stable IDs, dependency links,
   criteria and traceability. Keep unrelated work intact; record actual evidence.
   Updating a previously accepted document changes its current hash and requires
   a new phase acceptance; preserve its earlier accepted hash in history. Track
   section obligations without adding a self-dependency or dependency cycle.
4. **Check separately.** Apply structural contracts, semantic review and required
   engineering evidence. Run the read-only gate:
   `python3 .sdlc-kit/scripts/validate.py --project . --state .sdlc/state/<scope>.json`.
   Before acceptance it may report missing approval; resolve every other failure
   before presenting a checkpoint. The executable neither asks nor writes approval.
   Populate `semantic_review.artifact_reviews` from actual inspection, criterion
   by criterion, with rationale and real section references; bind the actual
   contract hashes in `semantic_review.contract_hashes`. Never auto-fill PASS
   from a profile. State the authored frontier: a domain draft is not a full ADR,
   planned TC/TASK work is not execution, and old acceptance cannot waive a newly
   identified content gap.
5. **Present and ask.** Show every path and SHA-256, dependency snapshot, meaningful
   changes, decisions, assumptions, risks and validation/evidence results. Ask
   Accept / Reject / Revise / Pause through the native tool for document outputs only;
   code, tests and config (contract `file`) are bound by fresh passing evidence, and
   coding questions use ordinary decision questions, never a hash-approval box. Review can be offered
   as an inspection action followed by the same checkpoint, not an approval.
6. **Record actual response.** Rehash the entire presented set immediately before
   recording. If any byte or dependency changed, re-present and ask again.
   Append the real response record; never manufacture a human identity,
   timestamp, response reference or acceptance for fixture/test convenience.
   After each safe boundary (state write, recorded response, finished slice or
   blocker) save progress with `python3 .sdlc-kit/scripts/context.py save <scope>`
   (context save, summary JSON on stdin). Saving never replaces the gate or a response.
7. **Finish only on PASS.** Rerun the gate against current bytes. Structural PASS,
   semantic PASS, required passing evidence and fresh explicit Accept are all
   mandatory. Atomic entry stops; an explicitly selected composite proceeds to
   its next phase only after this phase's checkpoint passes.

## Decision rules

- Mandatory FAIL cannot be waived by Accept, urgency, a lightweight profile,
  “ship it,” or a nonmandatory risk exception. Missing tools/input/evidence means
  BLOCKED; invalid structure or failing mandatory tests means FAIL.
- Reject preserves drafts/history and blocks dependents; ask reconsider,
  regenerate or stop. Revise preserves history, gathers feedback and restarts
  checks/presentation. Pause, cancellation, timeout, tool error and silence grant
  no acceptance. Permission dialogs and plan-mode exits are not artifact approval.
- Conditional N/A needs contract permission, rationale and human review; phase
  acceptance itself is never N/A. Policy changes require separate authorization,
  new validation and reacceptance, not a release-time waiver.
- Artifact acceptance does not authorize installation, commit, merge, push,
  deploy, production containment, destructive rollback or cleanup. Obtain scoped
  action authorization separately. Do not reset/discard user work or install globally.

## Outputs and validation

Canonical artifacts, contained evidence files, semantic review bound to current
hashes, append-preserved decisions and resumable state. Report PASS / FAIL /
BLOCKED honestly, and NOT_RUN for unexecuted tests (never as gate success).
Prompt instructions and JSON cannot authenticate humans or prevent arbitrary
filesystem writes; invoked validators check data, not runtime-wide enforcement.

## References

- [Native checkpoint operations](../../../.sdlc-kit/references/governance-checkpoints.md)
- [State, traceability and resume](../../../.sdlc-kit/references/governance-state.md)
- [Reuse boundaries and provenance](../../../.sdlc-kit/references/README.md)
