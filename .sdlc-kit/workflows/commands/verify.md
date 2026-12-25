# /sdlc-verify
Purpose: execute actual verification and resolve requirement/result traceability.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/verification.md` and
contract `verification` in `.sdlc-kit/contracts/phases.json`. Require implementation
and accepted TC/requirements. Cite the passing test gate when the code is
unchanged, then run the E2E tests (Playwright for a web UI) and one light load run. Validate/checkpoint report, trace links and evidence.
Stop on fresh PASS/Accept; suggest code-review. No implicit code repair.
