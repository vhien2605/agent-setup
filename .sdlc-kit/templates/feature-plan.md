---
id: "<scope>:implementation-plan"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Implementation plan and evidence

## Purpose
`07-impl-plan.md` is the canonical TASK plan and TDD/evidence home. Planning
specifies future work; implementation records what really happened. Never
prepopulate passing logs, timestamps, exit codes, hashes or approvals.

## Vertical slices
Identify the first user-visible tracer bullet and later independent increments.
Explain outcome, dependencies, integration and risk; avoid horizontal-only tasks
such as "all database work" disconnected from an observable behavior.

## Tasks and dependencies
Repeat one record per independently verifiable task. IDs referenced elsewhere
link here rather than creating another task definition.

### TASK-001 — <slice outcome>
- Outcome: <observable increment and EPIC/STORY source>
- Requirements and tests: <FR/NFR and actual TC IDs>
- Affected paths: <planned source, test, contract/migration/document paths>
- Dependencies: <blocking TASK/input IDs and reason; explicit independence when none>
- Validation command: <trusted concrete invocation/environment and expected signal>
- Definition of done: <independent oracle, passing checks and checkpoint>
- Status: <planned/in progress/blocked/completed supported by actual evidence>

## Checkpoint review
| Checkpoint | Tasks covered | Status | Human decision |
|---|---|---|---|
| <after every 3-5 tasks, or one final checkpoint when fewer than 5 tasks> | <TASK IDs> | <not reached / presented / done> | <continue / adjust / stop, from the actual response> |

Summarize work done, files changed, test status and concerns at each checkpoint.
Never record a human decision that was not actually given.

## Validation and rollout
| Scope | Command | Environment | Failure action |
|---|---|---|---|
| <TASK/build/test/security/UI> | <trusted invocation or authorized manual action> | <versions/data/prerequisites> | <block/reproduce/remediate> |

Document migration applicability, rehearsal, rollback and operational authority.
No required check can be silently removed or weakened to obtain GREEN.

## Slice and changed paths
Before coding, label actual execution as pending and retain the intended file
scope. During implementation, record the actual paths and deviations per TASK.
Do not label files changed until they exist and have been inspected.

## Red and green evidence
During planning, explain the intended RED failure and independent oracle; actual
rows below are authored only after execution. The implementation phase requires
them and matching project-state evidence.

| TASK | Stage | Command | Timestamp | Exit | Log | Fingerprint |
|---|---|---|---|---|---|---|
| <TASK ID> | <actual RED/GREEN> | <actual invocation> | <real UTC time> | <actual exit> | <project .sdlc evidence path> | <tested source/artifact digest> |

Explain why RED failed for the intended missing behavior, what minimal code made
GREEN, and whether independent expectations still hold. Refactoring is separately
scoped and followed by rerun evidence, not smuggled into minimal GREEN.

## Design deviations and migrations
Record the observed cause, affected decisions/requirements, approval needed and
fresh tests. Do not rewrite historical decisions. Note applicable migration,
compatibility, cleanup, observability and rollback consequences.

## Acceptance criteria
- <Task graph is acyclic and maps behavior, TC, paths and trusted validation.>
- <Planning does not claim execution; implementation has real RED/GREEN evidence.>
- <Changed assumptions reopen affected upstream snapshots before dependent completion.>
