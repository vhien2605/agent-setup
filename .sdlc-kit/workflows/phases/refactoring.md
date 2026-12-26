# Behavior-preserving refactoring

Read `../README.md`, contract `refactoring`, accepted proposal/behavior boundary
and characterization tests. Load refactoring and verification; use architecture
deepening only for approved candidates. Compare smallest useful change to doing
nothing. Preserve observable behavior, error semantics, public interfaces and
performance budgets unless a separately accepted requirement changes them.
Use `.sdlc-kit/templates/refactoring.md` as section guidance in `03-design.md` (or recorded legacy `03-adr.md`); keep
implementation/evidence in `07-impl-plan.md` and `.sdlc` state. Hotfix uses
`01-analysis.md`; no standalone default refactoring report.

Execute approved changes incrementally: the focused characterization tests after each change,
the build and test command once at the end. Stop/reopen design when behavior or scope would change. Done when the
agreed boundary is preserved by real evidence. Checkpoint changed code/tests and
reports. The public refactor workflow additionally checkpoints investigation,
proposal, test design, verification and review; it is not a broad permission slip.

## Task branch (mandatory in git projects)
Before writing any code you MUST run
`python3 .sdlc-kit/scripts/git_branch.py start <scope> --type refactor`. Choose the type that
fits the task (feat, fix, hotfix, refactor, perf, chore, docs, test). Without git it
reports `NO_GIT`: work directly, do not run `git init`. It keeps uncommitted changes and
never commits or pushes; if git refuses to switch, report it and ask, without stashing or
discarding.

After the slice's tests pass, commit on that branch and run
`python3 .sdlc-kit/scripts/git_branch.py push` before the checkpoint; this flow is the
authority for that commit and push. When the user says the result is OK, ask one question
to merge, then run `python3 .sdlc-kit/scripts/git_branch.py merge --user-approved`. The
validator fails the checkpoint with `not-on-task-branch` or `not-pushed`.

## Code graph (mandatory when the project has one)
On status `DISABLED` or `UNDECIDED` skip this section and search the source.
You MUST read the graph before writing code: `python3 .sdlc-kit/scripts/code_graph.py
query <concept>` or `context <symbol>`, plus `impact <symbol>` before changing an existing
symbol; confirm the answer in the source. After the slice's tests pass, and before the
checkpoint, you MUST run `python3 .sdlc-kit/scripts/code_graph.py sync`. The validator
fails the checkpoint with `code-graph-not-consulted` or `stale-code-graph`. Never edit
`.sdlc/code-graph.json` by hand; disabling the gate is the user's decision. See Code graph
in `../README.md`.
