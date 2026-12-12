---
id: "<scope>:interfaces"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Interface contract index

## Purpose
Index editable consumer-facing contracts and their guarantees.

## Contract inventory
| Path | Kind/version | Producer/consumer | Requirement | Validation evidence |
|---|---|---|---|---|
| <actual contract path> | <OpenAPI/AsyncAPI/module/schema> | <owners> | <FR/NFR> | <log> |

## Protocol guarantees
Specify inputs/outputs, schema constraints, errors, retries, idempotency,
pagination, ordering and delivery guarantees as applicable.

## Compatibility and authorization
Define authorization/trust boundary, sensitive fields, versioning and consumer
migration/compatibility strategy.

## Applicability
State changed interfaces or a concrete reason no editable contract is needed,
with actual reviewer decision. N/A never skips the phase checkpoint.

## Acceptance criteria
- <Consumers can implement against actual validated guarantees.>
- <Every applicable contract file belongs to the presented artifact set.>
