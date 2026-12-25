# /sdlc-build
Purpose: implement accepted work incrementally, not as one blanket coding phase.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute the shared protocol for canonical implementation, using its phase
procedure/contract. Require accepted unblocked TASK/TC/design. Repeat the same
phase by independently verifiable vertical slice; native checkpoint actual
code/tests/evidence after **each** slice. Recheck dependency freshness between
slices. After the last slice run the build and test command once (the test gate).
Finish only after selected accepted tasks have fresh PASS/Accept; suggest
test. No scheduler, implicit commits or automatic delegation.
