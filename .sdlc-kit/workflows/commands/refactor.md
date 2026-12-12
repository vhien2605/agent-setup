# /sdlc-refactor
Purpose: perform a bounded, behavior-preserving refactor.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Core atomic phase: `refactoring` in `.sdlc-kit/contracts/phases.json`; execute its
procedure at `.sdlc-kit/workflows/phases/refactoring.md` under the shared protocol.

Safety envelope: before editing, require fresh accepted investigation/candidate
and design proposal plus characterization/test design. If absent, execute the
**same canonical** investigation → design → test-design phase procedures with a
separate native checkpoint after each. The design output is the scoped seam and
behavior boundary, not a broad redesign. Then execute refactoring and checkpoint
actual changed code/tests/evidence; execute verification → code-review using their
canonical procedures/checkpoints. No copied mini-procedures or slash invocations.

Stop when the bounded envelope is fresh PASS/Accept; suggest completion, not
release. Reuse existing valid safety prerequisites rather than regenerating them.
