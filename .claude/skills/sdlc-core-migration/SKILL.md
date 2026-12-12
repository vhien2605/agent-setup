---
name: sdlc-core-migration
description: Plan safe deprecation and API/schema migrations through additive expansion, bounded migration, compatibility checks, rehearsal and rollback.
---

# Migration

**Inputs:** affected consumers/data, accepted compatibility policy/design,
backfill/rehearsal/rollback constraints and operational authority.
Load governance and [expand-contract procedure](../../../.sdlc-kit/references/migration.md).

## Procedure
1. Inventory dependencies/owners and announce replacement/deprecation policy.
2. Plan expand → migrate bounded batches → verify → contract; keep old/new
   compatibility during mixed-version rollout.
3. Define flags, dual writes, backfill idempotency/throttling, reconciliation and
   explicit data rollback/forward-recovery limits; test on safe representative data.
4. Use `sdlc-core-task-planning` for blocking edges and integration verification.
5. Rehearse cutover/recovery; remove old forms only after proven no consumers remain.

**Rules:** Code rollback does not restore lost data. Destructive contract/cutover
or production work needs separate explicit authority and a current gate.
**Outputs/validation:** Migration/compatibility/recovery plan, rehearsal evidence,
data invariants and per-phase acceptance; exceptions never imply failed-gate PASS.
