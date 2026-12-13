---
id: "<scope>:release"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Release readiness and handoff

## Purpose
Feature `09-ship.md` or hotfix `03-ship.md` records readiness, final scope and
handoff. A plan is not an executed release, and artifact acceptance is not
authorization to commit, push, merge, deploy or operate production.

## Pull request
| Repository | PR | URL | Status |
|---|---|---|---|
| <repo> | <number or "not opened"> | <URL or "none"> | <actual: not authorized / opened / merged>  |

Do not invent a PR number or URL; opening a PR needs explicit authorization.

## Merge strategy
| Strategy | Rationale | Conflicts | Final build |
|---|---|---|---|
| <merge commit / squash / rebase, or "undecided"> | <why> | <conflicts found and resolved, or none inspected> | <PASS / FAIL / NOT RUN with evidence> |

## Readiness and authorization
| Action | Status | Authority | Evidence |
|---|---|---|---|
| <test/build/docs/commit/push/deploy> | <actual ready/blocked/not authorized/not executed> | <real scoped approval or missing authority> | <current gate/response/log> |

State release target, owner, version/diff scope and final gate results.
Link knowledge/context updates; do not claim synchronization without inspection.

## Deployment and migration plan
| Step | Prerequisite | Command or action | Verification | Owner |
|---|---|---|---|---|
| <ordered actual plan> | <accepted input/environment/authority> | <trusted command or manual action> | <observable success/failure> | <owner> |

Cover configuration, secrets delivery, compatibility, migration/backfill/flags
and staged rollout when applicable. Explicitly explain absent deployment or
migration in a local/demo scope. Never invent a PR URL or deployed version.

## Rollback and verification
| Trigger | Recovery action | Verification | Authority |
|---|---|---|---|
| <observable failed condition> | <safe scoped recovery> | <how previous behavior/data health is verified> | <responsible operator and actual permission> |

Distinguish reversal of agent-owned local experiments from destructive operational
rollback. Rehearsal is reported as executed only with actual evidence.

## Observability and ownership
Record health/error indicators, safe logging, support/handoff owner, remaining
risks and escalation. State which observations exist and which are only planned.

## Commit and handoff scope
| Path or artifact | Include or exclude | Reason | Status |
|---|---|---|---|
| <actual source/test/docs/settings/derived asset> | <policy decision> | <reproducibility/privacy/ownership rationale> | <actual committed/planned/not authorized> |

Link actual PR/merge choice only if authorized and performed. Exclude secrets and
unrelated work. Git policy is explicit; hidden folders are not automatically ignored.

## Final traceability
| Requirement | Verification evidence | Remaining risk | Disposition |
|---|---|---|---|
| <every in-scope requirement> | <current result/log/reference> | <specific residual risk or verified absence> | <ready/blocked/owned follow-up> |

## Post-pull setup
Provide verified runtime/version, configuration, setup, run/test and recovery
steps for the next engineer. Framework settings are installed once at project
root and reused; do not reinstall/copy the kit per phase or feature. Derived
indexes are conditional and rebuildable, never invented evidence.

## Acceptance criteria
- <Readiness, action authorization and actual release status are distinguished.>
- <Run/recovery/handoff steps and final traceability are supported by current evidence.>
- <Remaining blockers are visible; no unauthorized publication or operational change is implied.>
