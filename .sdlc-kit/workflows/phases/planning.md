# Task planning

Read `../README.md`, contract `planning`, accepted design/TC and
`sdlc-core-task-planning`. Break work into independently verifiable vertical
slices, including an early tracer bullet. Define TASK IDs, observable outcome,
linked FR/NFR/TC, dependency edges, changed boundary, completion criteria and exact
trusted validation commands. Use `.sdlc-kit/templates/feature-plan.md` for
`07-impl-plan.md`; group outcomes in `04-epics.md` with `.sdlc-kit/templates/epics.md`
without duplicating TASK definitions. Hotfix combines both in `01-analysis.md`.
For wide migrations load migration and sequence expand/migrate/contract with
rehearsal, rollback and integration-only exceptions explicitly approved.

Done when task dependencies are acyclic, granularity and seams are confirmed, and
each slice can be validated without completing all implementation first. Missing
design decisions become decision work, not speculative tasks. Validate and
checkpoint; do not publish tickets or create an execution scheduler.
