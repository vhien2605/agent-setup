# Verification only

Read `../README.md`, contract `verification`, accepted TC/requirements and actual
implementation. Load verification and applicable specialist procedures. Do not
repeat the build and test command if it passed on the current code: cite that log, otherwise
run it once. Then run the E2E tests (Playwright for a web UI) and one light load run as Test
scope in `../README.md` describes, and record them as evidence kinds `e2e` and `load`, or
write the N/A reason. Hotfixes run them only when the fix touches a user flow or its speed.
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
