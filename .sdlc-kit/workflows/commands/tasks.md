# /sdlc-tasks
Purpose: decompose accepted design/TC into dependency-linked vertical slices.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/planning.md` and
contract `planning` in `.sdlc-kit/contracts/phases.json`. Validate/checkpoint the plan,
TASK graph and per-task validation. Stop on fresh PASS/Accept; suggest implement.
No tracker publication or autonomous scheduler is implied.
