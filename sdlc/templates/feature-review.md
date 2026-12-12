---
id: "<scope>:review"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Verification and review

## Purpose
Single verification/traceability/review home: feature `08-review.md` or hotfix
`02-review.md`; no separate default test report or traceability JSON.

## Test execution
| Kind/TC | Actual command/environment | Exit/status | Log | Tested fingerprint |
|---|---|---|---|---|
| <check> | <execution> | <PASS/FAIL/BLOCKED/NOT_RUN> | <path> | <hash> |

## Requirement traceability
| FR/NFR | TC | TASK | Actual source/test path | Result/evidence |
|---|---|---|---|---|
| <ID> | <ID> | <ID> | <path> | <result/log> |

Machine-readable links live in `.sdlc` state; each requirement has complete
coverage or explicit assessment, with no silent disappearance.

## Failures and limitations
State unavailable checks, failing scope and manual/browser checks not run.

## Review baseline
Pin fixed diff, accepted inputs, reviewer method and independence limits.

## Spec findings
Assess originating requirements, scope and coverage separately.

## Standards findings
Assess correctness, architecture, tests and project conventions separately.

## Security findings
Record threat assessment, real checks and blockers or bounded applicability.

## Performance findings
Record actual comparable workloads/measurements/budgets or bounded applicability.

## Resolution and evidence
| Finding | Axis/severity | Path/criterion | Owner/remediation | Fresh evidence |
|---|---|---|---|---|
| <ID> | <axis> | <reference> | <action> | <result> |

Include outcome/retrospective notes here when needed, not an extra default file.

## Acceptance criteria
- <Mandatory current checks pass and requirement/task/test/results resolve.>
- <No blocking finding remains; separate phase conclusions are revalidated after edits.>
