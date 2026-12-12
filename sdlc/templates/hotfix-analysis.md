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

## Root cause and confidence
State supported cause or explicitly inconclusive result and bounded next step.

## Problem and scope
Define minimal desired behavior, stakeholder decision, exclusions and baseline.

## Requirements and criteria
Define stable FR/NFR/UC and source BR/PR references only as needed, with measurable
criteria and error/regression behavior; no broad redesign.

## Design and risks
Define affected seam/data/interfaces, failure behavior, compatibility and rollback.
Containment or production actions remain proposals until separately authorized.

## Test cases
Define TC IDs, requirement links, public seams, inputs and independent expected values.

## Tasks and dependencies
Define TASK IDs, acyclic blockers, changed paths and trusted validation commands.

## Red and green evidence
Record actual command/time, exit, `.sdlc` log path and tested hashes per slice.
Before execution record pending status rather than imagined results.

## Acceptance criteria
- <Minimal cause/delta/test/task boundaries are explicit and separately checkpointed.>
- <Implemented repair has actual current regression and typecheck evidence.>
- <Reject/Revise blocks subsequent repair/release until fresh approval.>
