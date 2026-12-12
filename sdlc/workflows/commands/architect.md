# /sdlc-architect
Purpose: evaluate architecture boundaries and consequential decisions.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `sdlc/workflows/README.md`, `sdlc/workflows/phases/architecture.md` and
contract `architecture` in `sdlc/contracts/phases.json`. Accepted requirements
or a preliminary decision brief are inputs. Validate/checkpoint HLD and
applicable ADRs; stop on fresh PASS/Accept. Return to SRS when choices alter it.
