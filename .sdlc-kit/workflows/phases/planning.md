# Task planning

Read `../README.md`, contract `planning`, accepted design/TC and
`sdlc-core-task-planning`. Break work into independently verifiable vertical
slices, including an early tracer bullet. Define TASK IDs, observable outcome,
linked FR/NFR/TC, dependency edges, changed boundary, completion criteria and exact
trusted validation commands. Use `.sdlc-kit/templates/feature-plan.md` for
`07-impl-plan.md`; map each TASK to the STORY in `04-epics.md` (written in the architecture phase)
without duplicating TASK or story definitions. Hotfix combines both in `01-analysis.md`.
For wide migrations load migration and sequence expand/migrate/contract with
rehearsal, rollback and integration-only exceptions explicitly approved.

Each TASK's validation command is its own test files plus typecheck. Plan the full build and
test command once, after the last slice. The E2E run and the light load run happen once, in
`/sdlc-test`; writing the E2E scripts belongs to the slices they cover. See Test scope in
`../README.md`.

Done when task dependencies are acyclic, granularity and seams are confirmed, and
each slice can be validated without completing all implementation first. Missing
design decisions become decision work, not speculative tasks. Validate and
checkpoint; do not publish tickets or create an execution scheduler.

Upstream defects: when this phase finds a defect, typo, contradiction or undeclared
assumption in an earlier document, do not work around it and do not only list it as a
deviation. Stop, name the owning document and the exact defect, and request a reopen of
that phase (it invalidates dependents); continue only after the owner fixes it or
explicitly accepts the deviation.
