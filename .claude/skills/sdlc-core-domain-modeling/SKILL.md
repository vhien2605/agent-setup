---
name: sdlc-core-domain-modeling
description: Sharpen domain language, bounded contexts and consequential ADRs while maintaining a pure glossary and retained decision history.
---

# Domain modeling

**Inputs:** accepted scope, glossary/context map, code and existing ADR convention.
Load governance and [domain/ADR practice](../../../.sdlc-kit/references/domain.md).

## Procedure
1. Challenge overloaded terms against concrete scenarios and actual code.
2. Resolve canonical terms with native questions and capture them immediately in
   the glossary; keep implementation and requirements out of the glossary.
3. Add context maps only for real multiple bounded contexts.
4. Record consequential trade-offs in concise ADRs with stable IDs, context,
   options, rationale, consequences and explicit status/relationships.

**Rules:** Respect existing homes. Retain superseded ADRs with links both ways;
never delete historical decisions to implement Matt's replaced-ADR convention.
**Outputs/validation:** Glossary/model and justified ADRs; check term consistency,
relationship semantics, references and fresh per-phase acceptance.
