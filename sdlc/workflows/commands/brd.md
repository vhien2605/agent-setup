# /sdlc-brd
Purpose: synthesize measurable business requirements from accepted discovery.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `sdlc/workflows/README.md`, `sdlc/workflows/phases/business.md` and
contract `business` in `sdlc/contracts/phases.json`. BRD may be a canonical
business section; preserve BR IDs and source links. Validate/checkpoint the
actual set, stop on fresh PASS/Accept and suggest product requirements.
