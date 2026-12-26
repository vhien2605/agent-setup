# Test design, before coding

Read `../README.md`, contract `test-design`, accepted requirements/design and
the design branches of TDD and verification. Agree externally observable seams
with the user. Choose stack-native commands and independent expected values;
use real dependencies where practical and isolate genuine external boundaries.
Define TC IDs, requirement references, inputs, steps, expected behavior, level,
environment and failure/regression cases in `06-testcases.md` using
`.sdlc-kit/templates/test-design.md`. Specialist checks follow actual risk.

Design the fewest TCs that cover critical paths and complex logic: main path, error path and
the edge cases that matter. Cover failure branches with unit and
integration TCs. Add one E2E TC per user story this change touches, for the main flow of its
flowchart, and a load TC only for an accepted load NFR; both run only if the user chooses them
in `/sdlc-test`. Race TCs only for contended writes. See Test scope in `../README.md`.

Done when every in-scope FR/NFR maps to a TC or an explicit accepted assessment
method, tests can fail for the intended defect, and costs/access are understood.
This phase designs tests; it does not claim they ran or write broad implementation.
Validate and checkpoint the strategy, seams and complete TC set before planning.

Upstream defects: when this phase finds a defect, typo, contradiction or undeclared
assumption in an earlier document, do not work around it and do not only list it as a
deviation. Stop, name the owning document and the exact defect, and request a reopen of
that phase (it invalidates dependents); continue only after the owner fixes it or
explicitly accepts the deviation.
