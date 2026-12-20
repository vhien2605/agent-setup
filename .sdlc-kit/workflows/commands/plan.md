# /sdlc-plan
Purpose: turn the accepted PRD into architecture (ADR + epics), the SRS, design, tests and tasks.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute the shared protocol and catalog phases domain → architecture (03-design, or recorded legacy 03-adr, + 04-epics) →
requirements (05-srs, derived from PRD, ADR and epics) → design → interfaces →
test-design → planning, loading canonical procedures/contracts at
each frontier. Interface payloads are conditional; assess applicability and
checkpoint the assessment even when no API/event contract is needed.
If requirements or planning expose a conflict with an accepted decision, reopen architecture or SRS, invalidate dependents and
obtain fresh checkpoints. Complete only with fresh PASS/Accept; suggest build.
