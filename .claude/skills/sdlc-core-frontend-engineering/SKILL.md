---
name: sdlc-core-frontend-engineering
description: Build scoped production UI with existing design-system fidelity, responsive states, accessible interactions and project-native runtime verification.
---

# Frontend engineering

**Inputs:** accepted UI behavior/design/NFRs, existing components/tokens and TC.
Load governance and [reference-led UI practice](../../../.sdlc-kit/references/frontend.md).

## Procedure
1. Inspect existing patterns and supplied references; define hierarchy, primary
   action, responsive behavior, loading/empty/error/success states and rejected patterns.
2. Implement through `sdlc-core-test-driven-development` at agreed seams using
   project components/tokens/content rather than generic decorative defaults.
3. Verify focus, keyboard/forms, semantic markup, async errors, responsive layouts
   and realistic content. Route audit to `sdlc-core-accessibility`.
4. Run the focused project-native component tests and preserve evidence.
   Playwright flows are written and run in `/sdlc-test`, only when the user chooses E2E.

**Rules:** Accepted NFR sets WCAG version; no invented browser access, mandatory
new UI stack, copied proprietary design assets or unapproved dependency install.
**Outputs/validation:** Working scoped UI and state/runtime evidence, documented
coverage gaps and native implementation-phase acceptance.
