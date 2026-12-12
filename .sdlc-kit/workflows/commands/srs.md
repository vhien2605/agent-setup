# /sdlc-srs
Purpose: produce testable software requirements and quality criteria.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/requirements.md` and
contract `requirements` in `.sdlc-kit/contracts/phases.json`. Require accepted scope
and relevant ADRs; missing material architecture decisions block final acceptance.
Validate/checkpoint; stop on fresh PASS/Accept, suggest domain/architecture/design.
