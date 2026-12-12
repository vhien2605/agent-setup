---
id: "<scope>:release"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Release readiness

## Purpose
Plan a safe reversible release; acceptance is not deployment authorization.

## Readiness and authorization
Identify version/scope, fresh completion/evidence, owners, access prerequisites,
mandatory checks and separate authorization still needed.

## Deployment and migration plan
Specify ordered preflight, deploy, schema/data steps, rehearsal evidence, expected
signals and human-only operations. Label planned versus actually executed work.

## Rollback and verification
Define rollback triggers, reversible checkpoints, backup/restore validation,
compatibility limits and smoke/regression commands.

## Observability and ownership
Specify dashboards/alerts/logs, success thresholds, watch window, escalation and
named operational owners without exposing credentials.

## Acceptance criteria
- <Mandatory readiness/rehearsal evidence passes and rollback is understood.>
- <No unexecuted deploy is reported as complete or implicitly authorized.>
