---
id: "<scope>:product"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Business and product requirements

## Purpose
Define the product outcome and its business rationale in canonical `02-prd.md`.
Business and product have separate checkpoints over this same stable artifact ID.
Use the business contract before stories are authored; the product checkpoint
uses the complete feature-product contract. Future sections are not prior approval.

## Document control
| Field | Value |
|---|---|
| Scope/version/owner | <actual scope, revision and responsible owner> |
| Sources | <accepted discovery/baseline and actual response references> |
| Approval location | <durable state/approval path; never a made-up marker> |

Record meaningful changes and decisions separately. Preserve historical hashes;
do not edit the document to ACCEPTED after calculating its approval hash.

## Clarification log
| Question | Answer | Source | Status |
|---|---|---|---|
| <new ambiguity or reused confirmed decision> | <actual answer> | <response/source> | <resolved/blocked with owner> |

## Objectives and measures
| Objective | Baseline | Target | Measurement | Owner |
|---|---|---|---|---|
| <user/business outcome> | <observed baseline or explicit unknown> | <observable target and horizon> | <how measured> | <owner> |

## Business requirements
| ID | Need | Source | Priority | Measure |
|---|---|---|---|---|
| BR-001 | <business need, not an implementation choice> | <discovery/source> | <priority with rationale> | <observable success> |

## Business rules
| Rule | Authority | Exceptions | Owner |
|---|---|---|---|
| <authoritative invariant/decision> | <source or decision owner> | <actual exception or reason none> | <owner> |

## Users and outcomes
Describe actors, entry conditions, journey, success, failure and excluded users.
Distinguish the operator/decision owner from the feature's end user.

## Product requirements and stories
| ID | Capability | BR | Priority | Acceptance |
|---|---|---|---|---|
| PR-001 | <capability> | <BR IDs> | <priority and reason> | <observable product outcome> |

Repeat one record per actual story; link canonical BR/PR definitions rather than
copying them. A one-line story without acceptance behavior is insufficient.

### US-001 — <story title>
- Source: <BR and PR IDs plus relevant decision>
- Actor: <specific actor and starting context>
- Goal: <desired behavior and value>
- Description: <2-5 plain sentences a non-technical reader understands: trigger, main path, what happens when it fails>
- Acceptance criteria: <Given/When/Then for success, failure and important boundary; use numbered substeps after this summary as needed>

```mermaid
flowchart TD
    A(["<actor and trigger>"]) --> B["<main step>"]
    B --> C{"<decision or validation>?"}
    C -- "Yes" --> D(["<success outcome>"])
    C -- "No" --> E["<error handling>"]
    E --> F(["<failure outcome>"])
```

Every `US-*` record has its own flowchart: the actor's trigger, the main steps, each
decision as a `{}` node with labelled branches, and the success and failure ends.
Keep it at user level (no classes, tables or endpoints), quote labels, and make it
agree with the acceptance criteria.

## Validation and adversarial findings
| Finding | Severity | Disposition | Evidence |
|---|---|---|---|
| <contradiction, missing case, misuse or explicit reviewed absence of blockers> | <impact> | <fix/owned defer/block> | <specific review/criterion/source> |

State who challenged assumptions, what was checked and reviewer independence.
No findings is a conclusion requiring scope/evidence, not an empty table.

## Impact assessment
| Surface | Current | Proposed | Blast radius | Risk | Owner |
|---|---|---|---|---|---|
| <user flow/code/API/data/operations/security> | <observed baseline> | <change or bounded no-change> | <LOW / MEDIUM / HIGH with evidence> | <risk and mitigation> | <owner> |

HIGH blast radius requires explicit human approval before the next phase.

## Scope and exclusions
State the committed capability boundary and intentional non-goals. Record
assumptions/dependencies with owner and resolution frontier; materially unresolved
questions block the product checkpoint.

## Acceptance criteria
- <Every PR/story traces to a BR and has observable success/error criteria.>
- <Validation, adversarial review and impact findings are resolved or explicitly block.>
- <Separate business/product decisions bind the actual complete current bytes.>
