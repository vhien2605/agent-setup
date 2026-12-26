# /sdlc-test
Purpose: verification-only lifecycle stage.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute the shared protocol for canonical verification using
`.sdlc-kit/workflows/phases/verification.md` and its contract. Require actual
implementation and accepted requirements/TC. Run all unit and
integration tests once, or cite the passing test gate when the code is unchanged. Ask which of
E2E and load to run (E2E and load in `../README.md`), leaving out a type the prompt settles,
for example `only e2e` or `no load`. What the user did not choose must not run.
Checkpoint actual results and
traceability. Failures reopen implementation rather than permitting hidden fixes.
Complete with fresh PASS/Accept; suggest review.
