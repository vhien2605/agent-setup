# /sdlc-test-design
Purpose: agree test strategy, public seams, independent oracles and TC coverage.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/test-design.md` and its
`test-design` contract in `.sdlc-kit/contracts/phases.json`. Require accepted
requirements/design. Validate/checkpoint strategy and TC; stop on fresh
PASS/Accept and suggest tasks. Designing tests is not executing verification.
