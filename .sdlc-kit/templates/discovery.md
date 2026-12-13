---
id: "<scope>:discovery"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Discovery

## Purpose
State the problem, beneficiary, why now and decision this investigation enables.
Write project-specific content in the user's language. This is an authoring
template, not a completed artifact; replace every guidance row before checkpoint.

## Problem and stakeholders
Describe observed current behavior, desired outcome and affected stakeholders.
Distinguish user statements, repository facts and hypotheses. Name the decision
owner and an observable success measure; do not invent revenue or usage numbers.

## Clarification log
| Question | Answer | Source | Status |
|---|---|---|---|
| <material question> | <actual answer or blocker> | <actual response/document> | <resolved/blocked and owner> |

Do not invent interview questions or answers to fill the table. A confirmed intake
decision can be referenced once. Unanswered material questions block advancement.

## Existing system and evidence
| Surface | Observation | Evidence | Impact |
|---|---|---|---|
| <code/docs/users/integration> | <observed fact or explicit absence> | <real path/command/source> | <reuse/change/risk> |

For greenfield, state the inspected absence of existing code, not a fictional
code scan. Domain research includes source, relevance, confidence and limitations.

## Options and recommendation
| Option | Benefits | Costs and risks | Disposition |
|---|---|---|---|
| <credible approach or no-change> | <benefit> | <cost/risk> | <selected/rejected and reason> |

Compare actual alternatives proportionately. State proceed/pivot/stop, rationale
and what evidence would reverse that recommendation. PRFAQ is conditional;
record applicability rather than creating another default document.

## Domain research
| Topic | Source | Relevance | Confidence and limits |
|---|---|---|---|
| <domain concept, standard, competitor or prior art> | <real document/URL/command consulted> | <how it changes scope or options> | <confidence; what was not verified> |

Record only research actually performed. If none was done, say so in one row and
name the unknowns it leaves; do not paraphrase memory as research.

## PRFAQ applicability
State whether a Working-Backwards PRFAQ is needed (large or ambiguous feature) or
skipped because scope is small, with the reason. Do not create a PRFAQ just to fill space.

## Scope and exclusions
Define included outcomes, non-goals, project boundaries and shared baseline links.
Clarify whether this is a feature, investigation or disposable demonstration.

## Risks and decisions
Record assumptions with evidence/confidence, owner, verification frontier and
consequence if false. Distinguish decisions from unresolved questions and link
actual responses. Explain compatibility, privacy and operational concerns.

## Decision
| Decision | Rationale | Reversal evidence | Owner |
|---|---|---|---|
| <Proceed / Pivot / Kill> | <why, citing options and clarification answers> | <evidence that would reverse it> | <decision owner> |

Kill stops the flow; record the reason. Grill questions in the clarification log must
be grounded in the inspected existing system and must ask, not recommend.

## Acceptance criteria
- <Problem, options and recommendation have identifiable evidence and owners.>
- <Scope and success are observable; no unresolved material intake decision remains.>
- <Required semantic criteria have specific rationale and section references in state.>
