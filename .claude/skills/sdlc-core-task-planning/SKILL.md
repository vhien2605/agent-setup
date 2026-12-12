---
name: sdlc-core-task-planning
description: Plan dependency-linked tracer-bullet tasks with acceptance and verification; sequence wide refactors through expand-migrate-contract.
---

# Task planning

**Inputs:** accepted requirements/design/test cases, canonical task home and scope.
Load governance and [planning methods](../../../.sdlc-kit/references/planning.md).

## Procedure
1. Plan read-only against real repository evidence; protect incomplete plans.
2. Decompose into independently demonstrable vertical slices with stable TASK
   IDs, true blockers, acceptance criteria, TC/requirement links and commands.
3. Use expand/migrate/contract for wide mechanical changes; each batch stays green.
   Any integration-only green exception needs explicit approved design and final
   integrate/verify task; it never makes a failed mandatory phase pass.
4. Quiz granularity and dependencies through native questions, then write one
   canonical plan/task set in `07-impl-plan.md`, with epic grouping in
   `05-epics.md`; hotfix uses analysis sections. External trackers only index it
   when authorized.

**Rules:** Durable tickets describe behavior/contracts; dated likely-file hints
are advisory, not permanent requirements. No scheduler or automatic prefactoring.
**Outputs/validation:** Acyclic plan, no missing requirement/task/TC references,
per-task verification and native planning acceptance before production edits.
