---
name: sdlc-core-requirements-engineering
description: Discover intent and decision frontiers, synthesize BRD/PRD/SRS requirements, or define scoped feature deltas without repeating settled interviews.
---

# Requirements engineering

**Inputs:** accepted context/business scope, stakeholder statements, existing
baseline, relevant preliminary ADRs. Load governance and
[requirements methods](../../../.sdlc-kit/references/requirements.md).

## Procedure
1. Choose discovery or synthesis. Discovery resolves real uncertainties;
   synthesis uses confirmed conversation/repository facts without re-interviewing.
2. Intent discovery asks one material question at a time with a recommendation.
   Design discovery groups only independent frontier decisions within the native
   tool's limits. Recompute the frontier after each answer; look up facts yourself.
3. Restate outcome, beneficiary, why now, measurable success, binding constraints
   and exclusions in the user's language. Confirm through native questions.
4. Draft proportionate business/product/software sections with stable
   BR/PR/FR/NFR/US/UC IDs, sources, measurable criteria and explicit deferred scope.
5. Link feature deltas to accepted baselines. If architecture determines a
   requirement, checkpoint preliminary design first; reopen affected requirements
   when later design contradicts them.

**Rules:** Native `question`/`AskUserQuestion` replaces upstream prose transport;
shared understanding is not file acceptance. Canonical docs first; no automatic
tracker publication. Material unanswered decisions block.
**Outputs/validation:** Current phase spec, trace links and open-question status;
review testability/contradictions and obtain a separate acceptance for each phase.
