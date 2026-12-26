---
name: sdlc-core-test-driven-development
description: Design agreed behavioral test seams and implement one RED to minimal GREEN slice, with independent oracles and separate controlled refactoring.
---

# Test-driven development

**Inputs:** accepted criteria/test design/TASK, agreed public seams, stack commands.
Load governance and [upstream TDD guidance](../../../.sdlc-kit/references/testing.md).

## Procedure
1. In test design, propose existing highest-leverage public seams, what each
   catches/misses and critical-path coverage; obtain native confirmation before
   writing tests at new seams.
2. Discover actual stack/test commands. Choose independent known expected values
   from requirements or worked examples, not a copy of implementation arithmetic.
3. Write one behavioral test; run it and preserve the relevant RED failure.
   Repair syntax/environment failures before claiming behavioral RED.
4. Implement only enough production code for this slice to pass; run focused
   GREEN and typecheck regularly. The full suite is deferred to `/sdlc-test` by the
   project's test policy: run only the unit and integration tests covering this code and
   report that the rest waits.
5. Queue cleanup for the immediately following separate controlled review/refactor
   activity (`sdlc-core-refactoring`); rerun tests after each refactor.

**Rules:** Canonical loop is RED → minimal GREEN, not inline refactoring.
Avoid horizontal test batches, internal collaborator mocks, database side channels,
tautologies and mock drift. Prefer real dependencies; external mocks need documented
contracts. Seam coverage governs; small/medium/large sizes govern cost, not quotas.
**Outputs/validation:** Tests, real red/green logs and criterion links. For bugs,
prove the regression detects the original fault when safely possible. Record
gaps honestly; governance controls separate test-design and implementation exits.
