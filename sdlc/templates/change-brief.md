---
id: "<scope>:change-brief"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Lightweight change brief

## Purpose
Keep a low-risk change proportionate without losing distinct phase checkpoints.

## Problem and scope
<a id="discovery"></a>
Describe current/desired behavior, stakeholders, source evidence and exclusions.

## Business and product delta
<a id="business-product"></a>
Define BR/PR/US IDs, sources, measurable outcomes and priorities; link baseline.

## Requirements and criteria
<a id="requirements"></a>
Define FR/NFR/UC IDs and observable Given–When–Then criteria, including errors and
compatibility. Resolve material ambiguity before acceptance.

## Design and risks
<a id="design"></a>
Describe affected seam/data/interfaces, alternatives, failure behavior and
rollback. Link an ADR only for consequential trade-offs.

## Test cases
<a id="test-design"></a>
Define TC IDs, requirement references, independent expected values, regression
coverage, public seams and trusted environment/commands.

## Tasks and dependencies
<a id="planning"></a>
Define TASK IDs as vertical slices with FR/NFR/TC links, blockers and validation.

## Acceptance criteria
- <The bounded delta has no unresolved material decision or coverage gap.>
- <Every producing phase is separately accepted for its actual file snapshot.>
- <Implementation evidence, verification and review remain separate actual artifacts.>
