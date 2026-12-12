---
id: "<scope>:implementation"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Slice implementation evidence

## Purpose
Record actual implementation and evidence for one accepted vertical slice.

## Slice and changed paths
Link TASK/FR/NFR/TC and actual source, test, contract and migration files.
Declare the complete checkpoint artifact set, including executable paths.

## Red and green evidence
| Stage | Actual command/time | Exit | Log path | Tested content fingerprint |
|---|---|---|---|---|
| RED | <execution> | <actual nonzero> | <log> | <hash/revision> |
| GREEN | <execution> | <actual zero> | <log> | <hash/revision> |

Explain why RED failed for the intended behavior and how independent oracles
exercise the agreed seam. Separate historical RED logs from mandatory GREEN
evidence; required passing checks include targeted tests and typecheck.

## Design deviations and migrations
Record actual deviation/reopened decision, schema/data impact, compatibility,
rollback and separately scoped refactor activity with tests rerun.

## Acceptance criteria
- <Current slice passes real agreed tests/typecheck and contains no speculative extra work.>
- <Evidence identifies actual commands, logs and current tested content.>
