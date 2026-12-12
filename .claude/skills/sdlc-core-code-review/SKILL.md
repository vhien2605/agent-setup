---
name: sdlc-core-code-review
description: Review a pinned change against separate Spec and Standards axes, including correctness, simplicity, architecture, security and performance evidence.
---

# Code review

**Inputs:** resolvable fixed point, diff plus untracked files, accepted spec/ADRs,
documented standards and tested-content evidence. Load governance and
[review methods](../../../.sdlc-kit/references/review.md).

## Procedure
1. Resolve baseline and inspected head/worktree state; establish exact review scope.
2. Read accepted requirements and all relevant standards. Review tests before code.
3. Keep Spec and Standards assessments separate; inspect correctness, readability,
   architecture, security and performance. Verify callers/guards before alleging bugs.
4. Use fresh independent reviewers only when authorized/supported; otherwise make
   separate passes and disclose reduced independence.
5. Preserve both source reports and their ordering. Add a gate index with source,
   dimension, severity, location, evidence, fix and retest; do not rerank across axes.

**Rules:** No spec means required compliance BLOCKED, not PASS. Zero findings is
valid; distinguish pre-existing issues. Review current worktree evidence honestly
rather than discarding unrelated edits to manufacture a clean checkout.
**Outputs/validation:** Durable reports/index, no unresolved mandatory blocker,
evidence freshness and native review-phase acceptance.
