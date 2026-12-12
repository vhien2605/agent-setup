# /sdlc-implement
Purpose: implement one accepted, unblocked vertical slice using RED/minimal GREEN.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `sdlc/workflows/README.md`, `sdlc/workflows/phases/implementation.md` and
contract `implementation` in `sdlc/contracts/phases.json`. Require accepted
TASK/TC/design. Validate actual code/tests/evidence and checkpoint this slice.
Stop on fresh PASS/Accept; suggest verify or another slice without auto-invoking it.
