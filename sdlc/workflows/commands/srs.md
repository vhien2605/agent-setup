# /sdlc-srs
Purpose: produce testable software requirements and quality criteria.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `sdlc/workflows/README.md`, `sdlc/workflows/phases/requirements.md` and
contract `requirements` in `sdlc/contracts/phases.json`. Require accepted scope
and relevant ADRs; missing material architecture decisions block final acceptance.
Validate/checkpoint; stop on fresh PASS/Accept, suggest domain/architecture/design.
