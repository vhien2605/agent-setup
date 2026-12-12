---
name: sdlc-core-architecture-design
description: Design deep modules, select public seams, assess architectural friction and record scoped HLD/LLD/ADR alternatives.
---

# Architecture design

**Inputs:** accepted requirements or preliminary decision brief, constraints,
domain vocabulary, code/ADRs and affected quality attributes. Load governance and
[deep-module methods](../../../.sdlc-kit/references/architecture.md).

## Procedure
1. Scope by user pain and recent hotspots; inspect real friction before proposing.
2. Compare alternatives using interface depth, leverage, locality and deletion
   test. Put behavior behind small interfaces; adapters require real variation.
3. Describe boundaries, interactions, data ownership, errors and quality risks;
   distinguish module vocabulary from legitimate deployment/API terminology.
4. Present candidates before broad restructuring; record selected design and ADR
   conflicts. Use `sdlc-core-interface-design` for protocol contracts.
5. Persist accepted HLD/LLD/ADR content in project docs; diagrams are optional views.

**Rules:** No mandatory fresh-agent fanout or temp/CDN-only deliverable. If allowed
delegation is unavailable, disclose reduced independence. Reopen stale requirements.
**Outputs/validation:** Durable alternatives/design/ADRs, traceable trade-offs and
testable seams; check compatibility, failure modes and native phase acceptance.
