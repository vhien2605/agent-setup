# /sdlc-security
Purpose: assess actual threat surface and remediate blocking security findings.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `sdlc/workflows/README.md`, `sdlc/workflows/phases/security.md` and
contract `security` in `sdlc/contracts/phases.json`. Require relevant context,
diff and criteria. Validate/checkpoint findings and real rerun evidence; stop on
fresh PASS/Accept and suggest performance/completion. No blanket risk waiver.
