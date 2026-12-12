# /sdlc-feature
Purpose: deliver a bounded delta in an existing system without regenerating baseline.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute the shared protocol and feature catalog row through canonical procedures.
First inspect accepted context/constraints/glossary/spec/ADRs and validate baseline
freshness. Missing baseline context becomes a separately checkpointed canonical
onboarding/constraints phase; do not invent acceptance.

Use `docs/features/<scope>/`; link baseline IDs and write only changed requirements,
design and knowledge. Execute spec delta → plan delta → implementation slices →
verification → specialist review → completion/release as catalog phases. Every
producing phase has its own native checkpoint. Changed baseline invalidates
affected deltas transitively. Finish only with fresh PASS/Accept; no implicit deploy.
