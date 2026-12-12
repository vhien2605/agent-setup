---
id: "<scope>:implementation-plan"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Implementation plan and evidence

## Purpose
Feature `07-impl-plan.md` is the single TASK and implementation/TDD evidence home.

## Vertical slices
Define tracer bullet and independently verifiable user-visible increments.

## Tasks and dependencies
| ID | Outcome | FR/NFR/TC references | TASK blockers | Completion criterion |
|---|---|---|---|---|
| TASK-001 | <slice> | <IDs> | <IDs or none> | <proof> |

## Validation and rollout
Record trusted per-task commands, environment/cost, migration expand/migrate/
contract sequencing, rehearsal/rollback and explicitly approved exceptions.

## Slice and changed paths
For implemented slices link actual source/tests/contracts/migrations and TASK.
Before coding state explicitly that execution is pending; never fabricate results.

## Red and green evidence
| Slice/stage | Actual command/time | Exit | Log under .sdlc | Tested fingerprint |
|---|---|---|---|---|
| <TASK/RED or GREEN> | <execution> | <actual status> | <path> | <hash> |

Explain intended RED failure and independent oracle. Machine evidence lives in
`.sdlc` state, not a default per-feature implementation.json.

## Design deviations and migrations
Record reopened upstream decisions, compatibility, rollback and separately scoped
refactoring with tests rerun. Historical approvals preserve earlier plan versions.

## Acceptance criteria
- <TASK graph is acyclic with observable outcomes and trusted validation.>
- <Implemented slices have current real GREEN evidence and separate checkpoints.>
