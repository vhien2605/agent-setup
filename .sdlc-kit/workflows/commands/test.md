# /sdlc-test
Purpose: verification-only lifecycle stage.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute the shared protocol for canonical verification using
`.sdlc-kit/workflows/phases/verification.md` and its contract. Require actual
implementation and accepted requirements/TC. Checkpoint actual results and
traceability. Failures reopen implementation rather than permitting hidden fixes.
Complete with fresh PASS/Accept; suggest review.
