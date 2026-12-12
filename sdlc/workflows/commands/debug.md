# /sdlc-debug
Purpose: investigate symptoms with a tight evidence-supported diagnosis loop.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `sdlc/workflows/README.md`, `sdlc/workflows/phases/investigation.md` and
contract `investigation` in `sdlc/contracts/phases.json`. Validate/checkpoint
reproduction, hypotheses and cause/confidence; stop on fresh PASS/Accept.
Suggest delta requirements/refactoring/planning; investigation does not authorize fixes.
