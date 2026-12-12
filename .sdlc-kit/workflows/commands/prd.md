# /sdlc-prd
Purpose: express accepted business scope as product requirements and stories.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute `.sdlc-kit/workflows/README.md`, `.sdlc-kit/workflows/phases/product.md` and
contract `product` in `.sdlc-kit/contracts/phases.json`. Link PR/US to BR; validate
and checkpoint actual outputs. Stop on fresh PASS/Accept; suggest SRS or a
preliminary architecture decision when needed.
