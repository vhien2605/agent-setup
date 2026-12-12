# Verification only

Read `../README.md`, contract `verification`, accepted TC/requirements and actual
implementation. Load verification and applicable specialist procedures. Execute
trusted targeted/regression/build/typecheck commands against current content;
capture logs, environment, exit codes and tested fingerprints. Browser/manual
checks require actual runtime evidence; unavailable checks are NOT_RUN/BLOCKED.

Use `.sdlc-kit/templates/feature-review.md` for `08-review.md` (hotfix `02-review.md`).
Populate state requirements/test_cases/tasks/results/evidence and corresponding
traceability sections in that same review file; no extra report/traceability JSON.
Each FR/NFR links TC, TASK, actual source/test
paths and result/evidence. List untested scope honestly. This phase reports and
verifies; fixes reopen implementation and invalidate affected evidence/approvals.

Done when required checks really pass and every in-scope requirement has resolvable
coverage/results. Validate and checkpoint combined review and actual evidence set;
machine links remain in `.sdlc` metadata.
