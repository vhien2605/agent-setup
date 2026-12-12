# /sdlc-hotfix
Purpose: make a minimal urgent repair without bypassing acceptance or regression.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default lightweight.
Execute shared protocol and hotfix catalog phases. Start investigation, then a
minimal delta spec with explicit design/risk boundary, test-design, planning,
minimal implementation, regression verification, risk-proportionate review,
completion and release readiness. Use `docs/hotfixes/<scope>/`; lightweight brief
may combine spec/design/TC/TASK sections, but each phase retains a checkpoint.
Reject blocks fix/release; Revise creates a new snapshot and requires reacceptance.
Preserve real red regression and rollback evidence. No broad redesign or emergency
production authorization is inferred. Complete only with fresh PASS/Accept.
