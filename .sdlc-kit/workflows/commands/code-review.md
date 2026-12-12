# /sdlc-code-review
Purpose: review a fixed diff separately against Spec and Standards.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/code-review.md` and
contract `code-review` in `.sdlc-kit/contracts/phases.json`. Require actual diff,
applicable accepted spec/design and results. Validate/checkpoint findings after
blocking resolutions; stop on fresh PASS/Accept and suggest specialist review.
