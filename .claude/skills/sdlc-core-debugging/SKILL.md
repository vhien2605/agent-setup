---
name: sdlc-core-debugging
description: Diagnose failures or regressions using a tight red-capable reproduction loop, minimization, falsifiable hypotheses and root-cause regression evidence.
---

# Debugging

**Inputs:** exact symptom, environment, logs, change history and probe authority.
Load governance and [stop-line/tight-loop methods](../../../.sdlc-kit/references/debugging.md).

## Procedure
1. Stop unrelated feature work; preserve/redact evidence.
2. Build and actually run one tight red-capable command for the user's exact
   symptom. Pin seeds/time/data; for flakes record and improve reproduction rate.
3. Minimize one element at a time until all remaining elements are load-bearing.
4. Rank 3–5 falsifiable hypotheses; probe one variable, recording verdicts.
5. Apply minimal root-cause fix through TDD, verify the focused regression and
   the reported symptom, then remove scoped temporary instrumentation.

**Rules:** No loop means request access/redacted capture and report BLOCKED, not
speculation-as-diagnosis. AFK permits only authorized nonmaterial probes; material
decisions/acceptance pause. Production instrumentation needs separate permission.
**Outputs/validation:** Reproducer, hypotheses/evidence, supported root cause or
explicit inconclusive result, regression report and investigation checkpoint.
