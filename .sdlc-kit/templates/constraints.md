---
id: "<scope>:constraints"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Engineering constraints

## Purpose
Define the agreed quality floor and non-negotiable boundaries for <scope>.

## Constraints and quality floor
| Constraint | Rationale/source | Measurable floor | Owner |
|---|---|---|---|
| <platform/security/quality/cost> | <source> | <threshold> | <owner> |

## Commands and negative controls
| Trusted project command | Required scope | Actual control/evidence path | Failure behavior |
|---|---|---|---|
| <command> | <files/environment> | <positive/negative control> | <exit/error> |

## Conflicts and exceptions
Record conflicting constraints, actual decisions and exception owner/expiry.
An exception cannot waive failed mandatory checks or phase acceptance.

## Acceptance criteria
- <Each required check has an identified command and supported environment.>
- <No unresolved material constraint conflict remains.>
