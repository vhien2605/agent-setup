# Code review

Read `../README.md`, contract `code-review`, accepted spec/design/results and
`sdlc-core-code-review`. Pin the diff baseline, include untracked in-scope files,
and inspect actual code. Keep separate Spec and Standards conclusions; index
correctness, architecture, tests, security, performance/accessibility where
applicable without hiding scope misses behind a combined score.
Use `.sdlc-kit/templates/feature-review.md` for `08-review.md` (hotfix `02-review.md`),
preserving verification/traceability. Cite paths, evidence, severity,
requirement/decision, owner and concrete remediation for each finding.

Reuse the verification evidence while the tested content is unchanged; run only a check
that is missing, never an E2E or load test the user did not choose. See Test scope in
`../README.md`.

Use authorized native delegation only when available and permitted; otherwise
perform separate passes and state the independence limitation. Fixes reopen
implementation/verification. Done when blocking findings are resolved with fresh
evidence. Validate and checkpoint the report; specialist phases remain distinct.
