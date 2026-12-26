# Verification only

Read `../README.md`, contract `verification`, accepted TC/requirements and actual
implementation. Load verification and applicable specialist procedures. Run all
unit and integration tests once, never asked about; if they passed on the current code cite
that log. E2E (Playwright for a web UI) and load tests are the user's choice: take it from the
prompt or ask the one question of E2E and load in `../README.md` before starting the app. What
the user did not choose must not run; no answer means not chosen. A hotfix asks only when the
fix touches a user flow or its speed.
Capture logs, environment, exit codes and tested fingerprints; unavailable checks are
NOT_RUN/BLOCKED. Check every item of the Acceptance floor before PASS.

Use `.sdlc-kit/templates/feature-review.md` for `08-review.md` (hotfix `02-review.md`).
Populate state requirements/test_cases/tasks/results/evidence and corresponding
traceability sections in that same review file; no extra report/traceability JSON.
Each FR/NFR links TC, TASK, actual source/test
paths and result/evidence. List untested scope honestly. This phase reports and
verifies; fixes reopen implementation and invalidate affected evidence/approvals.

Done when required checks really pass and every in-scope requirement has resolvable
coverage/results. Validate and checkpoint combined review and actual evidence set;
machine links remain in `.sdlc` metadata.
