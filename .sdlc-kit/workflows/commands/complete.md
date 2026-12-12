# /sdlc-complete
Purpose: reconcile delivered scope and durable documentation/knowledge.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/completion.md` and
contract `completion` in `.sdlc-kit/contracts/phases.json`. Require fresh accepted
verification/review. Validate/checkpoint completion and changed docs; reaccept
affected upstream snapshots. Stop on fresh PASS/Accept and suggest release readiness.
