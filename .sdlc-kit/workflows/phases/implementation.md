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
