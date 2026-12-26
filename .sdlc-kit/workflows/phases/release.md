# Release readiness, not implicit deployment

Read `../README.md`, contract `release`, fresh accepted completion/deployment
context and delivery's readiness branch. Load migration/CI/telemetry/versioning
only where needed. Prepare version/scope, preflight checks, deployment sequence,
data migration/rehearsal, rollback triggers/procedure, monitoring, smoke checks and
named owners. Use `.sdlc-kit/templates/release.md` for `09-ship.md` (hotfix
`03-ship.md`), preserving completion/handoff sections; no extra default release doc.

Distinguish readiness evidence from actions not executed. Check production access,
authorization and human-only steps without exposing credentials. Actual deploy,
publish, push, destructive rollback or cutover requires separate explicit
authorization. Done when readiness and reversibility are supported by actual
required evidence; no mandatory failure can be waived. Validate and checkpoint.

State in the release question that Accept also closes the scope. After an Accept with PASS
run `python3 .sdlc-kit/scripts/scope.py close <scope> --response-ref "<answer>"`, so later
work elsewhere does not turn this scope red. See Closing a scope in `../README.md`.
