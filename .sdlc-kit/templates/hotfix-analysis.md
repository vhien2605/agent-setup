---
id: "<scope>:analysis"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Hotfix analysis and repair plan

## Purpose
Single hotfix `01-analysis.md` combines diagnosis, bounded delta, TC/TASK and
implementation evidence without removing any phase checkpoint.

## Reproduction and impact
Record symptoms, affected scope, minimal reproduction and real red-capable loop.

## Hypotheses and experiments
Compare falsifiable causes through one-variable experiments with actual logs.

| Hypothesis | Experiment | Expected | Observed | Evidence |
|---|---|---|---|---|
| <specific cause> | <actual one-variable probe/command> | <prediction> | <real observation> | <log/path/source> |

## Root cause and confidence
State supported cause or explicitly inconclusive result and bounded next step.

## Containment and remediation proposal
Separate any urgent containment proposal from the permanent minimal repair.
Name affected guarantees, side effects, verification and required operational
authority. No production action is authorized by this analysis or its acceptance.

## Problem and scope
Define minimal desired behavior, stakeholder decision, exclusions and baseline.

## Requirements and criteria
Define stable FR/NFR/UC and source BR/PR references only as needed, with measurable
criteria and error/regression behavior; no broad redesign.

### FR-001 — <regression guarantee>
- Source: <bug report/baseline/actual decision>
- Preconditions: <reproducing state and permissions>
- Inputs: <concrete values and validation>
- Main flow: <observable repaired behavior>
- Postconditions: <resulting state/data guarantee>
- Error cases: <failure, denial and boundary behavior>
- Acceptance criteria: <independent expected outcome>

## Design and risks
Define affected seam/data/interfaces, failure behavior, compatibility and rollback.
Containment or production actions remain proposals until separately authorized.

## Test cases
Define TC IDs, requirement links, public seams, inputs and independent expected values.

### TC-001 — <regression case>
- Requirements: <FR/NFR IDs>
- Preconditions: <state/environment>
- Data: <normal, failing and boundary values>
- Steps: <ordered reproduction actions>
- Expected result: <independent observable result>
- Oracle: <baseline/requirement/known value>
- Automation: <real planned test path/command and owner>

## Tasks and dependencies
Define TASK IDs, acyclic blockers, changed paths and trusted validation commands.

### TASK-001 — <minimal repair>
- Outcome: <observable repaired behavior>
- Requirements and tests: <FR/NFR/TC IDs>
- Affected paths: <actual/planned source/test/contract paths>
- Dependencies: <blockers or explained independence>
- Validation command: <trusted concrete command>
- Definition of done: <regression proof and current checks>
- Status: <planned/in progress/blocked/completed with evidence>

## Red and green evidence
Record actual command/time, exit, `.sdlc` log path and tested hashes per slice.
Before execution record pending status rather than imagined results.

| TASK | Stage | Command | Timestamp | Exit | Log | Fingerprint |
|---|---|---|---|---|---|---|
| <TASK ID> | <actual RED/GREEN> | <invocation> | <real UTC time> | <actual exit> | <real .sdlc path> | <tested content hash> |

## Acceptance criteria
- <Minimal cause/delta/test/task boundaries are explicit and separately checkpointed.>
- <Implemented repair has actual current regression and typecheck evidence.>
- <Reject/Revise blocks subsequent repair/release until fresh approval.>
