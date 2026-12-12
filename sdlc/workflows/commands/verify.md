# /sdlc-verify
Purpose: execute actual verification and resolve requirement/result traceability.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `sdlc/workflows/README.md`, `sdlc/workflows/phases/verification.md` and
contract `verification` in `sdlc/contracts/phases.json`. Require implementation
and accepted TC/requirements. Validate/checkpoint report, trace links and evidence.
Stop on fresh PASS/Accept; suggest code-review. No implicit code repair.
