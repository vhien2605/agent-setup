# Onboarding

Read `../README.md`, contract `onboarding` and `sdlc-core-project-context`.
Inspect repository routing, stack/version files, entry points, tests, CI, existing
specs/ADRs and operational docs. Cite actual paths; distinguish verified facts,
stakeholder statements and unknowns. Determine greenfield/brownfield and scope.
Create/update context using `.sdlc-kit/templates/context.md` at
`docs/project/overview.md` or an existing equivalent. Do not overwrite shared facts
with feature assumptions. Capture validation command candidates, ownership,
integration boundaries and sensitive-data constraints.

Done drafting when another engineer can locate the actual system entry points
and distinguish evidence from unknowns. Validate the `context` contract, review
semantics and checkpoint the full output set through `.sdlc-kit/gates/phase-gate.md`.
Atomic onboard stops after fresh Accept; next candidate is constraints.
