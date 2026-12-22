# Product requirements

Read `../README.md`, contract `product`, accepted business scope and the
requirements-engineering synthesis branch. Identify users, journeys, outcomes,
priorities and exclusions. Define PR and US IDs referencing BR; preserve each
fact's canonical home. Write measurable story criteria without presuming internals.
Update `02-prd.md` with `.sdlc-kit/templates/feature-product.md`, retaining business
sections, or hotfix `01-analysis.md`; no extra standalone default PRD.

Every user story is written for a reader: a short plain-language `Description` and
its own Mermaid `flowchart` of the use-case logic (trigger, steps, decision branches,
success and failure ends) that matches the acceptance criteria. The validator reports
`missing-story-diagram` for a story without one; see the template.

Done when every in-scope product capability has a user/outcome, linked business
reason and explicit boundary. Validate and checkpoint. If an unresolved technical
decision prevents a testable requirement, propose a preliminary architecture
checkpoint before requirements; do not silently invent a constraint.
