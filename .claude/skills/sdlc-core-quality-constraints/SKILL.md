---
name: sdlc-core-quality-constraints
description: Establish engineering floors, measured budgets, ratchets and negative-control evidence; inspect weakening of tests or quality gates.
---

# Quality constraints

**Inputs:** accepted context, existing standards/checks, stakeholder budgets.
Load governance and [constraint engineering](../../../.sdlc-kit/references/constraints.md).

## Procedure
1. Detect existing stack-native lint/type/test/security/budget mechanisms.
2. Use native questions to settle binding dimensions, defaults and trade-offs.
3. Write canonical `CONSTRAINTS.md` or existing policy: floor, numeric limits,
   measured-only values, ratchets, exception owner/reason/expiry and commands.
4. Propose installation/wiring separately for authorization. Demonstrate clean,
   deliberate violation and checker-error controls before claiming enforcement.
5. Compare the bar and tests with the baseline; review suppressions, skips,
   deleted assertions, thresholds, stubs, secrets and unexplained exceptions.

**Rules:** Ratchet from measured reality; no lowered bar to obtain green.
An approved policy change is not permission to waive another mandatory gate.
**Outputs/validation:** Constraints, measurements and control evidence; semantic
conflicts resolved, commands actually run, per-phase native acceptance.
