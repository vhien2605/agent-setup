# Domain language and boundaries

Read `../README.md`, contract `domain` and `sdlc-core-domain-modeling`.
Inspect existing glossary and code before coining terms. Challenge ambiguous or
overloaded words with concrete scenarios. Record preferred/avoided terms,
relationships, bounded contexts and ownership in `GLOSSARY.md` or a scoped model,
using `.sdlc-kit/templates/domain.md` as section guidance. Local modeling belongs in
`03-design.md` (or recorded legacy `03-adr.md`) or hotfix `01-analysis.md`, not another default file.
Setup creates baseline terminology only; later
planning revisits actual requirements without fabricating future entities.

Done when named scenarios use consistent language and cross-context ownership is
explicit. Implementation details stay out of the pure glossary. Consequential
trade-offs route to architecture/ADR; preserve superseded ADR history. Validate
and checkpoint the changed glossary/model, including shared baseline dependencies.

When an accepted change replaces an earlier accepted version, ask in the same question which
open scopes it affects and record it once with `scope.py amend`; see Changing a shared
document in `../README.md`.
