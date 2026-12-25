---
name: sdlc-core-refactoring
description: Perform separately controlled behavior-preserving simplification or approved module deepening with characterization and regression coverage.
---

# Refactoring

**Inputs:** approved behavior boundary/candidate, callers, constraints and tests.
Load governance and [simplification/deepening](../../../.sdlc-kit/references/refactoring.md).

## Procedure
1. Understand why the current structure exists before touching it.
2. Establish passing characterization at agreed public seams; propose uncertain
   interface changes through `sdlc-core-architecture-design` first.
3. Change one scoped design concern at a time; rerun focused tests after every change.
4. Verify identical externally observable behavior, error modes and performance
   obligations; use `sdlc-core-verification` for durable evidence.

**Rules:** This is separate from RED → minimal GREEN. No simplify-ignore source
mutation hook. Remove obsolete tests only with proven replacement coverage,
retained criterion links and explicit scoped approval; no silent weakening.
**Outputs/validation:** Accepted proposal, scoped changes, before/after behavioral
evidence and review; every required refactoring checkpoint remains mandatory.
