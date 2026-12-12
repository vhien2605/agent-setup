---
name: sdlc-core-delivery
description: Assess release readiness or selectively design CI gates, observability and authorized versioning with staged rollout and verified recovery.
---

# Delivery

**Inputs:** accepted verification/review/completion, operational constraints and
explicit branch/action scope. Load governance and only the matching section of
[delivery methods](../../../.sdlc-kit/references/delivery.md).

## Procedure
1. **Readiness:** verify quality/security/performance/accessibility/docs, flags,
   migration/recovery rehearsal, rollout thresholds, owner and post-launch checks.
2. **CI branch, when requested:** inspect existing native checks; propose scoped
   wiring. Prove clean/violation/error controls without weakening checks.
3. **Telemetry branch, when needed:** write on-call questions first; select
   structured logs, bounded-cardinality RED/USE metrics and traces; verify
   correlation, alerts and runnable runbooks.
4. **Versioning branch, when authorized:** inspect staging for unrelated/secrets,
   use atomic intent-based changes, project version policy and human changelog.
5. Persist readiness/rollout/rollback evidence and obtain this phase's acceptance.

**Rules:** Do not load all branches by default. Readiness is not deploy authority;
commit/tag/push/production rollout/rollback each need scoped authorization.
Mandatory failures cannot be waived; no automatic reset or worktree cleanup.
**Outputs/validation:** Applicable release plan/CI/telemetry/changelog, command
evidence, go/no-go and limits. Runtime post-launch checks only after authorized launch.
