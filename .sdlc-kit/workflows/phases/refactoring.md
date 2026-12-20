# Behavior-preserving refactoring

Read `../README.md`, contract `refactoring`, accepted proposal/behavior boundary
and characterization tests. Load refactoring and verification; use architecture
deepening only for approved candidates. Compare smallest useful change to doing
nothing. Preserve observable behavior, error semantics, public interfaces and
performance budgets unless a separately accepted requirement changes them.
Use `.sdlc-kit/templates/refactoring.md` as section guidance in `03-design.md` (or recorded legacy `03-adr.md`); keep
implementation/evidence in `07-impl-plan.md` and `.sdlc` state. Hotfix uses
`01-analysis.md`; no standalone default refactoring report.

Execute approved changes incrementally and rerun characterization/regression and
typecheck. Stop/reopen design when behavior or scope would change. Done when the
agreed boundary is preserved by real evidence. Checkpoint changed code/tests and
reports. The public refactor workflow additionally checkpoints investigation,
proposal, test design, verification and review; it is not a broad permission slip.
