---
name: sdlc-core-performance
description: Profile performance regressions, compare matched baseline measurements and retain only demonstrated improvements without correctness regressions.
---

# Performance

**Inputs:** workload, accepted budget, environment, baseline and scoped experiment.
Load governance and [measurement discipline](../../../.sdlc-kit/references/performance.md).

## Procedure
1. Measure representative baseline and variance before proposing optimization.
2. Profile to identify the bottleneck; change one variable at a time.
3. Repeat identical commands/conditions/budgets; compare gain with noise.
4. Keep only meaningful budget-compatible gains with passing correctness tests.
   Undo only your own scoped experiment; preserve unrelated work.
5. Record every accepted/rejected attempt and add regression guards.

**Rules:** No measurement means no improvement claim. Upstream “commit/revert”
means authorized savepoint/agent-owned undo, never automatic commit or reset.
**Outputs/validation:** Baseline/after measurements, trace, variance, experiment
ledger and budget verdict; native acceptance cannot waive failed mandatory budgets.
