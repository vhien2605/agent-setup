# /sdlc-code-review
Purpose: review a fixed diff separately against Spec and Standards.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `sdlc/workflows/README.md`, `sdlc/workflows/phases/code-review.md` and
contract `code-review` in `sdlc/contracts/phases.json`. Require actual diff,
applicable accepted spec/design and results. Validate/checkpoint findings after
blocking resolutions; stop on fresh PASS/Accept and suggest specialist review.
