# Architecture

Read `../README.md`, contract `architecture`, architecture-design and
domain-modeling procedures. Locate friction or quality drivers before proposing
structure. Compare meaningful alternatives, module depth/seams, ownership, data
flows and deployment boundaries against accepted PR/US/BR and constraints (the SRS follows this phase). Load interface, security
or performance procedures only for actual affected concerns.
Use `.sdlc-kit/templates/feature-architecture.md` for `03-design.md` (or recorded legacy `03-adr.md`), keeping architecture
and detailed design together; hotfix uses `01-analysis.md`. ADR sections preserve
consequential choices/history. No new decision means a reasoned ADR applicability
assessment, not another empty file.

Done when alternatives/consequences/quality risks are explicit and interfaces do
not expose internals merely for tests. Checkpoint HLD and applicable ADR/diagrams
as one output set. Also write `04-epics.md` with `.sdlc-kit/templates/epics.md`: vertical slices covering every PR/US with a conflict map, no horizontal layers. Requirements that the SRS later discovers reopen this phase. Preserve old ADRs
with supersession links; never rewrite history to hide changed decisions.
