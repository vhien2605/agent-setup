# Architecture

Read `../README.md`, contract `architecture`, architecture-design and
domain-modeling procedures. Locate friction or quality drivers before proposing
structure. Compare meaningful alternatives, module depth/seams, ownership, data
flows and deployment boundaries against accepted FR/NFR. Load interface, security
or performance procedures only for actual affected concerns.
Use `.sdlc-kit/templates/feature-architecture.md` for `04-adr.md`, keeping architecture
and detailed design together; hotfix uses `01-analysis.md`. ADR sections preserve
consequential choices/history. No new decision means a reasoned ADR applicability
assessment, not another empty file.

Done when alternatives/consequences/quality risks are explicit and interfaces do
not expose internals merely for tests. Checkpoint HLD and applicable ADR/diagrams
as one output set. Preliminary decisions return to requirements. Preserve old ADRs
with supersession links; never rewrite history to hide changed decisions.
