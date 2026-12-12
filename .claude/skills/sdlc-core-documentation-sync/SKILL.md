---
name: sdlc-core-documentation-sync
description: Reconcile accepted feature deltas into baseline requirements, APIs, architecture, glossary, README and release knowledge without duplicating facts.
---

# Documentation synchronization

**Inputs:** accepted delta/design/verification/review, canonical baseline docs,
glossary/ADRs, API contracts and existing documentation convention.
Load governance, [domain/ADR rules](../../../.sdlc-kit/references/domain.md) and
[spec evolution](../../../.sdlc-kit/references/requirements.md).

## Procedure
1. Build a change-to-document matrix covering behavior, contracts, operations,
   requirements, architecture and terminology.
2. Reconcile accepted shipped deltas into their canonical baseline/version;
   retain source delta links and deferred scope. Avoid copying facts into a wiki.
3. Update API examples, README, changelog, runbooks and glossary only where affected.
4. Retain superseded ADRs and factual qualifiers; inspect history for drift and
   say “cannot determine” where evidence is insufficient.
5. Record changed/unchanged-with-reason docs and invalidated acceptance downstream
   in existing canonical sections/state metadata, not a new completion document.

**Rules:** Completion is its own accepted phase, not release authorization.
**Outputs/validation:** Updated existing shared docs only, with completion
checkpoint metadata; verify
examples/links/IDs against actual code, semantic consistency and fresh acceptance.
