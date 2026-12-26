---
id: "<scope>:review"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Verification and review

## Purpose
Feature `08-review.md` or hotfix `02-review.md` owns actual verification,
traceability, findings and resolution. Distinguish verification, code review,
security and performance checkpoints; future specialist checks are not completed
because the file exists.

## Test execution
| Check or TC | Command and environment | Exit or status | Log | Fingerprint |
|---|---|---|---|---|
| <actual check/TC> | <executed command, versions and data> | <actual status/exit> | <real log path> | <tested content/revision> |

Include the test gate, and the E2E run (user stories covered) and load run (endpoints, level,
p95, error rate) when the user chose them. Otherwise write a list line:
`- E2E: NOT_RUN — <the user's answer>`, or `- Load: N/A — <reason>` when it cannot apply.
Record time, duration where relevant, failures,
skipped tests and tool errors. NOT_RUN is never a mandatory-gate success.

## Requirement traceability
| Requirement | TC | TASK | Source and test | Result or evidence |
|---|---|---|---|---|
| <every in-scope FR/NFR> | <IDs> | <IDs> | <real paths> | <actual result/log or blocker> |

## Failures and limitations
Describe reproduction, affected guarantees, confidence, manual/browser/scanner
checks not run and what remains blocked. Distinguish a bounded applicability
decision from an unavailable check. No accepted-risk waiver of mandatory failures.

## Review baseline
Pin diff/revision or exact changed paths/hashes, accepted input snapshots, scope,
review method and reviewer independence. Revalidate findings after source changes.

## Spec findings
Assess behavior against each accepted requirement, edge case and scope boundary.
Include incorrect omissions/expansions, trace gaps and concrete source locations.

## Standards findings
Assess correctness, architecture, tests, maintainability and local conventions
separately from Spec. State actual inspected scope even when no blockers are found.

## Security findings
At the security checkpoint:

| Boundary | Threat | Control or check | Result | Evidence |
|---|---|---|---|---|
| <actual trust crossing/asset> | <abuse/failure> | <review/test/scanner> | <actual outcome or blocker> | <path/command/log> |

Cover relevant credentials, authorization, input/origin/session controls, privacy,
dependencies and logs. Scanner output is not a substitute for semantic threat review.

## Performance findings
At the performance checkpoint:

| Workload | Environment | Measurement | Result | Budget | Evidence |
|---|---|---|---|---|---|
| <real workload or bounded applicability> | <matched runtime/data> | <actual method> | <measurement/limitation> | <accepted bound or no invented target> | <log/source> |

Do not invent a before/after comparison when no optimization was performed.
Optimization claims need comparable measurements and correctness reruns.

## Resolution and evidence
At code-review checkpoint and later relevant updates:

| Finding | Axis | Severity | Path or criterion | Resolution | Evidence |
|---|---|---|---|---|---|
| <actual issue or explicit reviewed absence of blockers> | <Spec/Standards/security/performance> | <severity> | <location/requirement> | <fix/owned blocker> | <fresh retest/review> |

Include impact/retest scope, remaining owners and retrospective lessons here
instead of generating separate default reviewer reports.

## Severity summary
| Finding | Severity | Resolution | Evidence |
|---|---|---|---|
| <finding, or a reviewed statement that none exist with scope checked> | <MUST FIX / SHOULD FIX / NOTED> | <fixed/deferred with owner/open> | <path, command or log> |

MUST FIX blocks shipping. After two review rounds with MUST FIX remaining, escalate to a human.

## Impact
| Area | Files changed | Blast radius | Confidence | Evidence |
|---|---|---|---|---|
| <module/surface> | <count from the actual diff> | <LOW / MEDIUM / HIGH> | <High/Medium/Low with basis> | <diff command or tool output> |

## Scope and working tree
| Check | Result | Evidence |
|---|---|---|
| Changes match the approved SRS scope | <yes/no with deviations> | <comparison reference> |
| No uncommitted or unrelated files remain | <yes/no> | <git status output> |

## Quality gate
| Check | Result | Evidence | Blocks ship |
|---|---|---|---|
| <build/compile, tests, static analysis, scanner or manual re-check> | <PASS / FAIL / NOT RUN> | <command and log, or reason unavailable> | <yes/no> |

A compile failure, blocker/critical issue or vulnerability is MUST FIX. An unavailable
scanner is NOT RUN with a manual re-check, never PASS.

## Acceptance criteria
- <Evidence matches current source/artifact snapshots and requirements resolve to real results.>
- <Current-phase findings have locations, severity, disposition and fresh evidence.>
- <No unresolved mandatory failure or unavailable required check is disguised as PASS.>
