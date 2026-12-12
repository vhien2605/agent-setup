# Native checkpoint operations

This is framework-owned procedure, not an upstream question-tool claim.

## Transport

1. Discover the available runtime tool and its actual schema. OpenCode uses
   `question`; Claude Code uses `AskUserQuestion`. Supply meaningful labels and
   descriptions through that schema. Preserve custom/free-form responses.
2. For intake, recommend a concrete choice and explain consequences. Intent
   discovery asks one material uncertainty at a time; design discovery may batch
   only independent decisions, within the runtime's verified limits.
3. For acceptance, present the exact artifact set first: IDs, canonical paths,
   SHA-256 digests, dependency digests, important changes, decisions, assumptions,
   unresolved risks, structural/semantic/evidence outcomes and coverage limits.
4. Ask **Accept**, **Reject**, **Revise**, **Pause**. If Review is offered, inspect
   the selected files and re-ask; Review is not a stored approval decision.
   Explain that Accept approves only the displayed snapshot, not deployment,
   future phases or changed files.
5. A custom answer is preserved literally and clarified if it does not
   unambiguously choose a decision. Recommendations, “use your judgment,” earlier
   design authorization and permissive tool prompts are not new artifact Accept.

Unavailable native question tool, cancellation, dismissal, error, silence or
unattended timeout: report BLOCKED and preserve pending state. Do not substitute
plain chat, auto-select the recommendation or infer a positive response. A
runtime's permission to continue after timeout does not satisfy this framework.
Do not invent tool-call IDs; use a real durable transcript/response reference,
and explicitly report when the runtime cannot provide one.

## Hash-bound recording

Prepare and validate drafts before presenting them. Hash raw file bytes with
SHA-256, not a rendered view or normalized text. Include every produced artifact
and every required dependency, including transitive inputs. Approvals live in
state/approval history outside approved content, avoiding self-referential hashes.

After the actual answer, reread and rehash the entire displayed set. Compare
with the presented snapshot. Any change, including a dependency-only edit,
invalidates this pending response: show the changed snapshot and ask again.
Append `{decision, artifacts, dependencies, timestamp, source, response_ref}`.
`artifacts` and `dependencies` are maps from stable artifact ID to SHA-256.
The dependency map includes every transitive ancestor; the newest decision for
each artifact wins and rejection blocks all dependent progression.
Use the real UTC response time, runtime tool name and real response reference;
preserve the user's actual words in the referenced response record.

Persist state atomically using a project-local temporary sibling file, flush
and rename, preserving previous valid decisions. Do not overwrite accepted
history or rewrite an old response to cover new bytes. Never run metadata
commands or accept a fixture's synthetic response as human interaction.

## Decision handling

| Decision | Operational consequence |
|---|---|
| Accept | Rehash, append actual response, rerun gate; complete only if all mandatory dimensions PASS. |
| Reject | Preserve drafts and history; mark current artifacts rejected, block dependents; ask reconsider/regenerate/stop. |
| Revise | Preserve prior versions/response; collect specific feedback, edit, rerun checks, present new hashes and re-ask. |
| Pause | Preserve drafts, pending questions and next candidate; stop progression with no acceptance. |

A later Reject/Revise/Pause supersedes earlier effective acceptance for that
artifact set; an old Accept is not a fallback. Rejected inputs cannot drive an
accepted downstream phase. Reconsideration starts a new validation/presentation
cycle and requires a new explicit Accept.

## Gate and continuation

Run `python3 .sdlc-kit/scripts/validate.py --project . --state .sdlc/state/<scope>.json`
against current files. It is read-only and has no approval-writing CLI.
Separate structural validation, semantic judgment, actual engineering evidence
and real acceptance. Mandatory FAIL remains FAIL even after an Accept.
Missing required evidence remains BLOCKED; acceptance cannot waive it.

Atomic commands stop after their accepted phase and only suggest a next command.
An explicitly requested composite can continue only after every producing phase
passes its own checkpoint, including independently verifiable implementation
slices. A single final composite approval never covers intermediate phases.
