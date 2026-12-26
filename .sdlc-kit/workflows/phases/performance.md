# Performance review

Read `../README.md`, contract `performance`, accepted workloads/budgets, actual
baseline/diff and `sdlc-core-performance`. Establish a reproducible comparable
measurement before optimizing. Record environment, workload, warmup/sample size,
baseline/result, variance and trade-offs. Load debugging for regression diagnosis.
Use Performance findings in `08-review.md` (hotfix `02-review.md`) with
`.sdlc-kit/templates/feature-review.md`; keep actual
measurement files in the checkpoint.

Reuse the verification evidence while the tested content is unchanged; run only a check
that is missing, never an E2E or load test the user did not choose. See Test scope in
`../README.md`.

Done when claimed changes have actual comparable measurements and required budgets
pass. With no changed performance-sensitive surface, document a bounded assessed
applicability rationale; never invent benchmarks. Missing mandatory measurement
blocks, except a load run the user left out: report it as not measured, never as passed. Validate and checkpoint; shared report changes invalidate old snapshots.
