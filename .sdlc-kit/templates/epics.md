---
id: "<scope>:epics"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Epics, stories and ownership

## Purpose
`04-epics.md` decomposes value and ownership, not a second task backlog.
Link detailed TASK definitions in `07-impl-plan.md` and source stories in the PRD.

## Epics and outcomes
### EPIC-001 — <outcome title>
- Value: <observable user/business value>
- Requirements: <covered PR/US/BR IDs; FR/NFR are added only when the later SRS revisits this coverage>
- Scope: <included behaviors and deliberate non-goals>
- Owner: <responsible person/role; no fabricated agent delegation>
- Dependencies: <other epic/input IDs or justified independence>
- Definition of done: <demonstrable outcome, verification and review gate>

## Requirement coverage
| Requirement | Epic | Story | Gap |
|---|---|---|---|
| <every PR/US, and BR where applicable> | <EPIC ID> | <STORY ID> | <no gap with rationale or owned blocker> |

## Stories and ownership
### STORY-001 — <vertical slice>
- Source: <canonical PRD US and EPIC IDs>
- Acceptance criteria: <specific observable increment; link canonical Given/When/Then>
- Affected paths: <planned SOURCE and contract paths only; test files are named later by `06-testcases.md` and reused by the plan, never named here>
- Owner: <responsible implementer/reviewer>
- Dependencies: <blocking story/input IDs and why>

## Conflict map
| Path | Stories | Owner | Resolution |
|---|---|---|---|
| <shared or independently owned SOURCE path> | <STORY IDs> | <single accountable owner> | <ordering/interface rule; explain absence of overlap> |

## Slice relationships
Explain sequencing, integration boundaries and the first independently verifiable
tracer bullet. Every slice should deliver behavior rather than one horizontal
layer. Branch/delegation details appear only if actually authorized. TASKs remain
defined once in the implementation plan.

## Acceptance criteria
- <PR/US coverage is explicit with no silent omissions; the SRS later traces each FR to a STORY.>
- <Each story has an oracle, dependency and file ownership boundary.>
- <Conflict handling and integration sequence are justified, not generic boilerplate.>
