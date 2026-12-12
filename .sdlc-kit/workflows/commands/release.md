# /sdlc-release
Purpose: establish evidence-backed release, deployment and rollback readiness.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/release.md` and contract
`release` in `.sdlc-kit/contracts/phases.json`. Require fresh accepted completion
and deployment context. Validate/checkpoint release plans; stop on fresh
PASS/Accept. Actual deploy/push/publication requires separate authorization.
