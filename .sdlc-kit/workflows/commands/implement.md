# /sdlc-implement
Purpose: implement one accepted, unblocked vertical slice using RED/minimal GREEN.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/implementation.md` and
contract `implementation` in `.sdlc-kit/contracts/phases.json`. Require accepted
TASK/TC/design. Run only the unit and integration tests that cover the
changed code and the build; the full suite waits for `/sdlc-test`. Validate actual
code/tests/evidence and checkpoint this slice.
Stop on fresh PASS/Accept; suggest verify or another slice without auto-invoking it.
