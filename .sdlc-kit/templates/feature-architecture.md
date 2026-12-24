---
id: "<scope>:architecture"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Architecture and detailed design

## Purpose
Canonical decision/design home for new scopes: `03-design.md`. Existing scopes
retain their recorded `03-adr.md` home. This document evolves through domain,
architecture, design and interface checkpoints. Label the currently authored
sections and accepted frontier; a domain-only draft is NOT a completed ADR.
Written before `05-srs.md`: decide structure, boundaries, names and contracts here; the SRS derives detailed FR/NFR/EC from them and must reuse these names verbatim.

## Ubiquitous language
Link the shared glossary; document only affected invariants, bounded contexts,
ownership relationships and concrete normal/error/boundary scenarios.

## Current state and drivers
| Driver | Evidence | Constraint | Decision impact |
|---|---|---|---|
| <PR/US/BR, constraint or current behavior> | <accepted source/path/observation> | <binding limit> | <why this affects design> |

Describe existing structure, reusable code and integration boundaries. Greenfield
is an observed absence, not a fabricated existing-system architecture.

## Clarification log
| Question | Answer | Source | Status |
|---|---|---|---|
| <material design choice> | <actual answer or owned blocker> | <real decision reference> | <resolved/blocked> |

## Context and boundaries
Describe actors, system/module boundaries, data ownership and trust crossings.
Show public seams and who is responsible for validation, authorization, errors
and side effects. Use an inline context/component view when it clarifies actual
relationships; do not add diagram assets merely to fill a checklist.

## Decisions and alternatives
Repeat for each actual consequential decision, or link an applicable accepted
baseline ADR and explain reuse. Compare credible alternatives, including reuse
or no-change. Do not manufacture ADRs for trivial implementation details.

### ADR-001 — <decision title>
- Status: <proposed/accepted/superseded, with actual decision reference>
- Context: <problem, current state and affected consumers>
- Drivers: <PR/US/BR/constraints and evidence; the SRS is written after this document>
- Options: <credible alternatives and costs/benefits>
- Decision: <selected boundary/approach and applicability>
- Grill basis: <clarification-log answer(s) this decision rests on: "Based on answer X → chose Y because Z">
- Rationale: <why selected over alternatives under these constraints>
- Consequences: <benefits, negative trade-offs, risks and follow-up owners>
- Supersession: <actual superseded/superseding references or reason none>

## Components and interfaces
At design checkpoint:

| Component | Responsibility | Public seam | Inputs and outputs | Requirement |
|---|---|---|---|---|
| <component> | <owned behavior, not a file label> | <caller/test boundary> | <types and guarantees> | <PR/US or later FR/NFR> |

At interface checkpoint:

| Operation | Request | Success | Errors | Authorization | Compatibility |
|---|---|---|---|---|---|
| <concrete operation> | <schema/bounds> | <status/body/state> | <error mapping/retry> | <identity/permission/origin> | <consumers/versioning> |

## Data and interactions
Describe logical data, invariants, ownership, lifecycle and actual persistence
applicability. Walk through success and failure sequences, concurrency, time,
resource cleanup and side-effect ordering. Link SRS guarantees rather than
redefining them. Name the testability seams that later test design and the plan
must rely on (time source, randomness, fault injection, I/O boundaries) and who
owns them; test design and the plan reuse these names and never introduce an
undeclared seam such as an injected clock. Use inline state/ERD views only when applicable.

### Sequence — <flow name> (<US/PR IDs>)
Required from the design checkpoint: one block for each main flow that crosses two
or more components. Participants use the Components names; messages use the
Interfaces operation and event names; show at least one failure path with
`alt`/`else` or `opt`. One-component scope: omit the block and record it under
Applicability. The SRS links to the flow name instead of redrawing it.

```mermaid
sequenceDiagram
    participant A as <caller component>
    participant B as <callee component>
    A->>B: <operation>
    alt <success condition>
        B-->>A: <success result>
    else <failure condition>
        B-->>A: <error result>
    end
```

## Failure modes and compatibility
Cover partial failures, duplicate/concurrent requests, timeouts/retries,
credential/input abuse, dependency errors, data migration, rollback and affected
consumers. State behavior when configuration or an integration is unavailable.

## Quality attributes and risks
Relate performance/security/reliability/usability consequences to accepted constraints and PR/US quality expectations.
No numeric claim without measurement or an actual agreed budget.

## Readiness and risks
| Risk or gap | Impact | Mitigation | Owner | Status |
|---|---|---|---|---|
| <specific uncertainty/failure> | <affected guarantee> | <decision/check/action> | <owner> | <resolved/blocking/owned follow-up> |

## Applicability
For omitted diagrams, external protocols, migration or deployment models, state
the actual boundary, evidence, reason and reviewer. N/A is not an empty required
decision or a waiver of a phase checkpoint. Later sections may be pending before
their producing phase, but that is not acceptance of a complete design.
A scope with no cross-component flow records, as one list line:
`Sequence diagram: N/A — <reason>`.

## Acceptance criteria
- <Decisions compare real alternatives and satisfy the relevant accepted guarantees.>
- <Current-phase ownership, data/error behavior and readiness gaps are explicit.>
- <Design/interface phases fill their required tables and semantic checks before code.>
