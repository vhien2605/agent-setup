# Implement one vertical slice

Read `../README.md`, contract `implementation`, accepted TASK/TC/design and both
incremental-implementation and test-driven-development. Select one unblocked
independently verifiable slice. Run one behavioral test RED for the intended
reason, implement minimal GREEN, and run focused tests/typecheck. Preserve actual
RED/GREEN logs and fingerprints, independent oracles and approved seams.
Refactoring follows in a separately scoped review/refactor activity with tests
rerun; this is the accepted policy adaptation, not two unchanged upstream loops.

Record changed source/test/migration paths, commands, outcomes and deviations in
`07-impl-plan.md` (hotfix `01-analysis.md`) using the aggregate output-map template.
Populate evidence/artifact records in `.sdlc` state, not a per-feature JSON file.
Include executable changed
paths in the checkpoint artifact set with `file` contracts. Preserve unrelated
work. Applicable UI/security/migration/telemetry procedures load on demand.

Done when this slice's real required checks pass and no design blocker remains.
Validate and ask its own checkpoint. Repeat only after actual Accept when a
composite has another slice; atomic implement stops here. No automatic commit.

## Test scope
Run only the unit and integration tests that cover the code just added or changed, plus the
build or compile with typecheck. Never the whole suite, E2E or load tests here, not after the
last slice and not in the background; do not write E2E or load scripts either. The full suite
is deferred to `/sdlc-test`: report the focused checks that ran and say that it waits. Record
them as evidence kinds `unit`, `integration` and `build` (a suffix such as `unit-cart` is
fine); in `required_evidence` list the ones this slice owes. Do not repeat a passing command on
unchanged code. See Test scope and its Acceptance floor in `../README.md`.

## Task branch (mandatory in git projects)
Before writing any code you MUST run
`python3 .sdlc-kit/scripts/git_branch.py start <scope> --type <type>`. Choose the type that
fits the task (feat, fix, hotfix, refactor, perf, chore, docs, test). Without git it
reports `NO_GIT`: work directly, do not run `git init`. It keeps uncommitted changes and
never commits or pushes; if git refuses to switch, report it and ask, without stashing or
discarding.

After the slice's tests and build pass, commit on that branch and run
`python3 .sdlc-kit/scripts/git_branch.py push` before the checkpoint; this flow is the
authority for that commit and push. Offer the merge only after `/sdlc-test` passed on
the branch; when the user says the result is OK, ask one question to merge, then run `python3 .sdlc-kit/scripts/git_branch.py merge --user-approved`. The
validator fails the checkpoint with `not-on-task-branch` or `not-pushed`.

## Code graph (mandatory when the project has one)
On status `DISABLED` or `UNDECIDED` skip this section and search the source.
You MUST read the graph before writing code: `python3 .sdlc-kit/scripts/code_graph.py
query <concept>` or `context <symbol>`, plus `impact <symbol>` before changing an existing
symbol; confirm the answer in the source. After the slice's tests pass, and before the
checkpoint, you MUST run `python3 .sdlc-kit/scripts/code_graph.py sync`. The validator
fails the checkpoint with `code-graph-not-consulted` or `stale-code-graph`. Never edit
`.sdlc/code-graph.json` by hand; disabling the gate is the user's decision. See Code graph
in `../README.md`.
