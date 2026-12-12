# Curated engineering references

The `sdlc-core-*` skills compose selected engineering content from:

- Addy Osmani, `addyosmani/agent-skills`,
  revision `57d90c8b288b6d87787e6451f24af6e095ef4488`.
- Matt Pocock, `mattpocock/skills`,
  revision `26fa27ad68141638ee4bc87a99b37dbca79a13da`.

Read only the branch required by the current phase. These are selectively
retained upstream excerpts, not imported plugins, executable helpers or a second
workflow engine. Each source heading identifies original path/line range.
[Provenance](provenance.json) binds original full-file and local-file SHA-256
digests and records exact selection/adaptations. [Notices](../../THIRD_PARTY_NOTICES.md)
retain both MIT licenses. No VSAF content or Matt PR visual-summary content is
redistributed.

## Index

| Branch | Supporting reference |
|---|---|
| Context, authoritative facts, pointers | [context](context.md) |
| Floors, ratchets, check selection | [constraints](constraints.md) |
| Discovery, decision frontiers, deltas, synthesis | [requirements](requirements.md) |
| Glossary, retained ADR history | [domain](domain.md) |
| Deep modules, friction-first assessment | [architecture](architecture.md) |
| Protocol compatibility | [interfaces](interfaces.md) |
| Tracer bullets, blocking edges | [planning](planning.md) |
| RED/GREEN, seams, independent oracles | [testing](testing.md) |
| Thin-slice implementation | [implementation](implementation.md) |
| Independent review axes | [review](review.md) |
| Threat models | [security](security.md) |
| Matched performance measurement | [performance](performance.md) |
| Manual accessibility, browser trust | [accessibility](accessibility.md) |
| Reference-led production UI | [frontend](frontend.md) |
| Stop-line and tight repro | [debugging](debugging.md) |
| Behavior-preserving cleanup | [refactoring](refactoring.md) |
| Expand-contract | [migration](migration.md) |
| Release/CI/telemetry/versioning | [delivery](delivery.md) |
| Friction and measurable improvement | [retrospective](retrospective.md) |
| Native acceptance and state | [checkpoints](governance-checkpoints.md), [resume](governance-state.md) |

## Binding adaptations

Wrappers and governance deliberately replace upstream host/path/authority
assumptions. Native questions replace plain-chat interview transport. RED →
minimal GREEN is followed immediately by separately controlled review/refactor.
Behavioral seams govern coverage; resource size governs test cost, not a quota.
Retain superseded ADRs. Canonical project artifacts replace `spec/`, `tasks/`,
`.scratch/` and tracker-first defaults. Use normalized `sdlc-core-*` pointers.
No automatic commits, reset, global linking, installation, deployment, cleanup
or delegation. Independent review axes remain separate; disclose degraded
independence when native delegation is unavailable. No mandatory failure can
be waived; each producing phase has its own real acceptance.

Excerpts marked adapted have narrow textual edits called out in provenance.
Missing portions of an upstream file are intentionally not vendored and do not
silently add requirements, helpers or runtime assumptions.

The expanded core is self-contained for concrete hardening and fail-closed
scanner interpretation, interface errors/compatibility/idempotency, deep-module
vocabulary and dependency categories, UI state/accessibility/runtime verification,
and CI/readiness checks. Large worked hardening implementations remain pinned
upstream references. The scanner parser is quoted as a reference code block,
not installed tooling; installation and operational actions remain separately
authorized.
