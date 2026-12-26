# /sdlc-verify
Purpose: execute actual verification and resolve requirement/result traceability.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/verification.md` and
contract `verification` in `.sdlc-kit/contracts/phases.json`. Require implementation
and accepted TC/requirements. Run all unit and
integration tests once, or cite the passing test gate when the code is unchanged. Ask which of
E2E and load to run (E2E and load in `../README.md`), leaving out a type the prompt settles,
for example `only e2e` or `no load`. What the user did not choose must not run.
Validate/checkpoint report, trace links and evidence.
Stop on fresh PASS/Accept; suggest code-review. No implicit code repair.
