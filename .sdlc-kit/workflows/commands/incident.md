# /sdlc-incident
Purpose: investigate an incident and agree safe containment/remediation proposals.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default lightweight.
Execute shared protocol and incident catalog phases: investigation → design
(containment proposal) → planning (remediation plan) → retrospective.
Design uses the canonical design procedure to describe bounded containment,
failure/rollback and authorization; planning uses canonical tasks with owners,
validation and repair dependencies. They do not execute containment or code.
Capture redacted timeline, confidence, blast radius and actual evidence.
Checkpoint each proposal separately, then lessons/actions. Actual production
actions require separate authorization; remediation implementation belongs in an
accepted follow-up workflow. Complete only with fresh PASS/Accept for proposals.
