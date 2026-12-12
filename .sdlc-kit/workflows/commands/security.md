# /sdlc-security
Purpose: assess actual threat surface and remediate blocking security findings.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/security.md` and
contract `security` in `.sdlc-kit/contracts/phases.json`. Require relevant context,
diff and criteria. Validate/checkpoint findings and real rerun evidence; stop on
fresh PASS/Accept and suggest performance/completion. No blanket risk waiver.
