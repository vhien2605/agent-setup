---
id: "<scope>:completion"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Completion

## Purpose
Reconcile delivered scope, evidence and durable project knowledge.

## Accepted scope and evidence
Link fresh accepted requirements, verification, review and actual delivered paths.
Distinguish completed scope from deferred/non-goals.

## Knowledge synchronization
| Canonical document/API/glossary | Change | Source delta | Validation |
|---|---|---|---|
| <path> | <reconciled fact> | <accepted source> | <check/reference> |

Preserve ADR history and IDs. Changed baselines invalidate dependent snapshots;
record revalidation/reacceptance rather than pretending old hashes remain valid.

## Remaining risks and handoff
Record nonblocking risks, owner, operational handoff and next candidate phase.

## Acceptance criteria
- <Affected durable docs describe delivered behavior without duplicated facts.>
- <Mandatory verification/review remains fresh after synchronization.>
