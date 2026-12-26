# Security review

Read `../README.md`, contract `security`, actual threat surface/diff/security NFRs
and `sdlc-core-security`. Assess trust boundaries, authorization, sensitive data,
input validation, dependencies and abuse cases proportionately. Run applicable
trusted checks; distinguish tool findings from manual judgment and tool errors.
Use Security findings in `08-review.md` (hotfix `02-review.md`) with
`.sdlc-kit/templates/feature-review.md`; keep Spec,
Standards and performance sections with prior conclusions or reasoned applicability.

Reuse the verification evidence while the tested content is unchanged; run only a check
that is missing, never an E2E or load test the user did not choose. See Test scope in
`../README.md`.

Done when blockers are remediated and required evidence rerun; unresolved material
security risk blocks progression. Do not infer security from a clean dependency
scan alone. Validate and checkpoint this phase's exact report version. A shared
review-file change requires reacceptance of any affected earlier snapshot.
