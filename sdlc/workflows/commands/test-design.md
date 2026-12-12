# /sdlc-test-design
Purpose: agree test strategy, public seams, independent oracles and TC coverage.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `sdlc/workflows/README.md`, `sdlc/workflows/phases/test-design.md` and its
`test-design` contract in `sdlc/contracts/phases.json`. Require accepted
requirements/design. Validate/checkpoint strategy and TC; stop on fresh
PASS/Accept and suggest tasks. Designing tests is not executing verification.
