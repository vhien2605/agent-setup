---
id: "<scope>:product"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Product requirements

## Purpose
Translate accepted business intent into user-facing capability.

## Users and outcomes
Describe primary/secondary users, journeys, accessibility needs and success.

## Product requirements and stories
| ID | Requirement/story | BR reference | Priority | Observable criterion |
|---|---|---|---|---|
| PR-001 | <capability> | <scope:BR-001> | <priority> | <measure> |
| US-001 | As <user>, I want <behavior>, so <outcome> | <BR/PR reference> | <priority> | <criterion> |

### US-001 — <story title>
- Source: <BR and PR IDs>
- Actor: <specific actor and starting context>
- Goal: <desired behavior and value>
- Description: <2-5 plain sentences a non-technical reader understands: trigger, main path, what happens when it fails>
- Acceptance criteria: <Given/When/Then for success, failure and boundary>

```mermaid
flowchart TD
    A(["<actor and trigger>"]) --> B["<main step>"]
    B --> C{"<decision or validation>?"}
    C -- "Yes" --> D(["<success outcome>"])
    C -- "No" --> E["<error handling>"]
    E --> F(["<failure outcome>"])
```

## Scope and exclusions
Name included capabilities, dependencies, baseline links and deliberate non-goals.

## Acceptance criteria
- <Every PR/US has an accepted business source and observable user outcome.>
- <Priorities and excluded scope are explicit.>
