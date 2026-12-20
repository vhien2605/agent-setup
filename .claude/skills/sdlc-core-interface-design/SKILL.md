---
name: sdlc-core-interface-design
description: Define compatible API, event and data contracts with boundary validation, errors, authorization, pagination and idempotency.
---

# Interface design

**Inputs:** accepted scope/design, consumers, data model and compatibility policy.
Load governance and [contract engineering](../../../.sdlc-kit/references/interfaces.md).

## Procedure
1. Identify caller-visible behavior and invariants before implementation.
2. Draft protocol/data contract sections in canonical `03-design.md`/`05-srs.md`
   (or the recorded legacy `03-adr.md`);
   create editable OpenAPI/AsyncAPI assets only when genuinely needed.
   Define inputs, outputs, errors, authorization, validation, ordering and versions.
3. Specify pagination/cursors, retries and idempotency ownership/expiry for
   side-effecting operations. Prefer additive evolution; plan deprecation.
4. Use `sdlc-core-architecture-design` for uncertain module seams, and
   `sdlc-core-security` for trust-boundary risks.

**Rules:** Public quirks can be real commitments; tests alone do not prove
compatibility. Do not expose internals merely to make tests easier.
**Outputs/validation:** Contract, examples and compatibility/negative test cases;
validate syntax with approved project tools, review semantics and checkpoint.
