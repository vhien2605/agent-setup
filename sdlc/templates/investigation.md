---
id: "<scope>:investigation"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Investigation

## Purpose
Determine the smallest evidence-supported explanation and safe next decision.

## Reproduction and impact
State symptoms, affected users/data, actual environment, minimal reproduction,
expected/observed behavior and a red-capable feedback loop. Redact secrets.

## Hypotheses and experiments
| Hypothesis | Falsifiable prediction | One-variable experiment | Actual observation/log |
|---|---|---|---|
| <candidate cause> | <prediction> | <experiment> | <evidence> |

## Root cause and confidence
Separate facts from interpretation; state supported root cause or inconclusive
status and the next bounded experiment.

## Containment and remediation proposal
Describe proposed safe containment, minimal repair, regression test and rollback.
Production actions require separate authorization, even during an incident.

## Acceptance criteria
- <Evidence supports the stated confidence and impact.>
- <Next action is bounded and does not imply unapproved production access.>
