---
name: sdlc-core-verification
description: Design requirement-to-test evidence mappings or execute verification-only tests and report real results without silently implementing fixes.
---

# Verification

**Inputs:** accepted requirements/design/TC/tasks, actual implementation and commands.
Load governance and [behavioral criteria](../../../.sdlc-kit/references/testing.md).

## Procedure
1. Design branch: map every in-scope criterion to public seam, TC, task, source
   path and expected observable result; checkpoint strategy before implementation.
2. Execution branch: inspect tested bytes/environment and cite the build and
   test command that already passed on them; run it once only when no current result exists.
   Run the E2E tests and one light load run; other specialist checks only
   when an accepted TC requires them. Save real logs/exit codes.
3. Create stable result IDs with PASS/FAIL linked to evidence indexes, TC and
   requirements. Record commands, conditions, output paths and tested artifact hashes.
4. Compare coverage with criteria; report missing/unexecuted checks explicitly.
   Route fixes back through accepted delta/TDD work rather than changing code here.

**Rules:** `/sdlc-test` means verification, not another coding loop. Source inspection,
screenshots or synthetic fixtures alone do not prove runtime/interactive success.
**Outputs/validation:** Verification and RTM sections in canonical `08-review.md`
(hotfix `02-review.md`), not separate test-report/traceability documents; mandatory nonzero,
missing or stale evidence prevents PASS regardless of approval.
