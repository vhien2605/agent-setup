---
name: sdlc-core-incremental-implementation
description: Implement one accepted independently verifiable vertical slice, preserving scope, safe defaults, build health and rollback evidence.
---

# Incremental implementation

**Inputs:** accepted TASK/TC/spec/design snapshots and scoped edit authority.
Load governance, `sdlc-core-test-driven-development`, and
[slice discipline](../../../.sdlc-kit/references/implementation.md).

## Procedure
1. Confirm one task and its accepted prerequisite hashes; inspect baseline status.
2. Define the thin end-to-end slice, risk-first/contract-first where justified.
3. Execute RED before production change, then minimal GREEN under the TDD skill.
4. Check build, typecheck and only the unit and integration tests that cover the changed
   code; the full suite waits for `/sdlc-test`. Record actual modified source, tests,
   migration paths and evidence hashes. Use safe defaults and approved flags.
5. Run the immediately following controlled review/refactor activity separately;
   retain passing regression evidence and checkpoint this independently verifiable slice.

**Rules:** Record unrelated improvements without implementing them. No automatic
commit/reset/cleanup, worktree executor, tracker closure or blanket build approval.
**Outputs/validation:** Scoped code/tests and task/TDD evidence in canonical
`07-impl-plan.md` sections (hotfix analysis), not extra implementation documents;
stop at unexpected failures and obtain phase acceptance before the next slice.
