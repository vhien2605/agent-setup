---
id: "<scope>:verification"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Verification report

## Purpose
Report actual verification, not inferred behavior or another implementation pass.

## Test execution
| Kind/TC | Actual command/environment | Exit/status | Log | Tested fingerprint |
|---|---|---|---|---|
| <check> | <execution> | <PASS/FAIL/BLOCKED/NOT_RUN> | <path> | <hash> |

## Requirement traceability
| FR/NFR | TC | TASK | Actual source/test path | Result/evidence |
|---|---|---|---|---|
| <ID> | <ID> | <ID> | <path> | <result/log> |

Mirror these links in `.sdlc` runtime state; links resolve to
actual files/entities, not claims that a test exists.

## Failures and limitations
Record failing checks, unavailable environments/tools, manual/browser checks not
run and affected scope. NOT_RUN is not success. Fixes reopen implementation.

## Acceptance criteria
- <Every mandatory check passed for current content with actual evidence.>
- <All in-scope requirements have resolving coverage and result links.>
