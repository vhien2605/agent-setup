# Upstream engineering capabilities: inspected evidence and reuse proposal

Status: **DRAFT, for framework design review, not implementation authorization**
Inspection date: 2026-12-12
Scope: the two primary engineering repositories required by `yeu-cau.md`, sections 2, 4, 5 and 19. Native runtime specifications and VSAF are separate research workstreams.

Target integration context: `https://github.com/vhien2605/agent-setup`, local checkout `/home/hvu6582/workflow/agent-setup`, supplied baseline `bed552e633b051ba5262549b02c741f97d3e1729`. Target inspection confirmed existing `java-coding-standards`, `java-junit`, `java-springboot`, `brainstorming` and `find-skills` under both `.agents/skills/` and `.opencode/skills/`. Preserve all these files, existing agents and configuration; no migration or replacement is proposed. The target's `.agents/AGENTS.md` and `.opencode/AGENTS.md` also prohibit changing agent definitions without an explicit request.

Design assumption supplied by the parent session: future canonical project skills live at `.claude/skills/sdlc-*/SKILL.md` for both runtimes, and public commands have an `sdlc-` prefix. This research adopts that assumption without implementing it; current discovery/tool contracts are verified in `native-runtime.md`. The concrete curated IDs and atomic mapping are in section 6.5.

## 1. Reproducible provenance

Both repositories were actually cloned, without a shallow-history option, into a unique research directory. Inventory counts below come from the checked-out `SKILL.md` files, not a remembered catalog, installed local skills, search snippets, or the repositories' marketing descriptions.

| Source | Full inspected HEAD | HEAD commit date | Manifest version | Local research clone |
|---|---|---|---|---|
| `addyosmani/agent-skills` | `57d90c8b288b6d87787e6451f24af6e095ef4488` | 2026-12-02T21:46:18-08:00 | `0.6.19` | `/tmp/opencode/upstream-capabilities.MhKr0KVP/addy` |
| `mattpocock/skills` | `26fa27ad68141638ee4bc87a99b37dbca79a13da` | 2026-12-11T13:49:46Z | `1.3.2` | `/tmp/opencode/upstream-capabilities.MhKr0KVP/matt` |

Pinned source indexes:

- **[A]** [Addy repository tree][A], [skills][A-skills], [commands][A-commands], [references][A-references], [scripts][A-scripts], [hooks][A-hooks], [personas][A-agents], [evals][A-evals].
- **[M]** [Matt repository tree][M], [engineering skills][M-engineering], [productivity skills][M-productivity], [in-progress skills][M-beta], [misc skills][M-misc], [scripts][M-scripts].
- In this report, a path prefixed **A:** or **M:** is relative to that pinned tree. For example, **M:** `skills/engineering/tdd/SKILL.md` always means the revision above, not `main`. Skill inventory paths are obtained by appending `<name>/SKILL.md` to the linked bucket.

### Licensing and redistribution boundary

| Source | Verified license evidence | Obligations and cautions |
|---|---|---|
| Addy | [Root MIT LICENSE][A-license], copyright **2025 Addy Osmani**; `.claude-plugin/plugin.json` also declares MIT | Retain the copyright and permission notice in copies or substantial portions. Preserve upstream attribution and the exact source revision when later vendoring or adapting. |
| Matt | [Root MIT LICENSE][M-license], copyright **2026 Matt Pocock**; `.claude-plugin/plugin.json` also declares MIT | Same MIT notice obligation. Preserve per-asset credit files, not just the repository-level author name. |

This research adds original summaries and provenance links only. It does **not** vendor upstream skills, templates, scripts, or hooks into the project. Future reuse should record source repository, full revision, original path, license/notice location, unchanged/adapted status, and a short local-change rationale per asset.

Additional source-specific caution: **M:** [`skills/engineering/pr/CREDITS.md`][M-pr-credits] says the visual-summary guidance was reproduced almost word for word from Dex Horthy / HumanLayer's `show-me`. Keep that credit and verify the original material's license before redistributing those portions; the root MIT declaration alone is not a completed audit of third-party provenance. **A:** `constraint-driven-development` separately warns that Semgrep registry rules require their own redistribution-license check. Referencing a tool does not license its rules, dependencies, documentation, or logos for redistribution.

## 2. Addy inventory: all 26 skills

All entries below exist under [A: `skills/`][A-skills], each in `<name>/SKILL.md`. These are engineering procedures with YAML `name` and `description`, usually Overview / When to Use / workflow / rationalizations / red flags / verification sections. The proposed disposition is a design recommendation, not an assertion that an asset has already been integrated.

**Disposition vocabulary**

- **U**: reuse the upstream asset unchanged as a bounded procedure/reference; add input/output and acceptance handling outside it. Only use U when the body can actually be followed without contradictory instructions.
- **C**: compose complementary capabilities; preserve their responsibilities rather than duplicate a procedure.
- **A**: adapt a specific behavior, path, tool assumption, or conflict. Maintain an explicit deviation record.
- **O**: optional, scenario-specific, or outside the default pack.

| Skill | Inspected substantive capability | Stage | Proposed disposition |
|---|---|---|---|
| `accessibility-engineering` | Audit existing UI with automated axe/pa11y and manual keyboard/screen-reader checks; route new UI construction to frontend skill; audit targets WCAG 2.2 AA. | VERIFY, REVIEW | C; retain audit discipline and helper, distinguish source-only from runtime evidence. |
| `api-and-interface-design` | Contract-first public interfaces, compatibility/Hyrum's Law, consistent errors, boundary validation, idempotency keys, pagination and discriminated contracts. | PLAN, BUILD | U as API design procedure; compose with Matt's interface-depth vocabulary. |
| `browser-testing-with-devtools` | Real DOM, console, network, screenshots and performance verification; isolated profile and untrusted browser-content boundaries; explicitly requires Chrome DevTools MCP. | BUILD, VERIFY, MAINTENANCE | A at tool adapter boundary; do not mandate or invent an unavailable MCP server. |
| `ci-cd-and-automation` | Quality-gate pipeline, integration/E2E jobs, feeding failures to agents, preview deploys, feature flags, staged rollout, rollback and CI cost control. | SETUP, VERIFY, SHIP | U when CI work is explicitly authorized; project-native tools and approved gate placement. |
| `code-review-and-quality` | Correctness, readability, architecture, security and performance axes; tests-first review, severity classification, verify the claimed verification. | REVIEW | C/A with Matt review; preserve separate Spec and Standards results. |
| `code-simplification` | Understand callers and tests before changing working code; preserve exact behavior, project conventions and change scope; incremental verification. | REVIEW, MAINTENANCE | U as controlled simplification procedure; no mutating simplify-ignore hook by default. |
| `constraint-driven-development` | Interview after stack detection; written `CONSTRAINTS.md`; floor against suppressions, skipped tests, stubs, secrets and weakened bars; measurable commands, budgets, ratchets, exceptions and negative controls. | SETUP, VERIFY, REVIEW | C/A; keep mechanism, adapt only approval/tool installation and local contract linkage. |
| `context-engineering` | Hierarchical project rules, specs, source and errors; selective context packing; protect contracts and acceptance criteria; restartable sessions. | SETUP, all phases | C with Matt context-pointer writing and handoffs; measured model capacity, not hard-coded budgets. |
| `debugging-and-error-recovery` | Stop the line; reproduce, localize, reduce, root-cause fix, regression guard, end-to-end confirmation; error output is untrusted data. | VERIFY, MAINTENANCE | C with Matt feedback-loop-first diagnosis. |
| `deprecation-and-migration` | Deprecation policy, replacement/announcement/incremental migration/removal, strangler and adapters, feature flags, database expand-contract. | PLAN, BUILD, SHIP, MAINTENANCE | U as migration procedure; compose with Matt's wide-refactor ticket sequence. |
| `documentation-and-adrs` | Existing-convention-first ADRs; retain/supersede historical ADRs; APIs/README/changelog; preserve factual qualifiers during prose edits; history-based documentation drift with an explicit “can't tell” outcome. | PLAN, REVIEW, SHIP | C/A with Matt domain practice; choose one ADR lifecycle and artifact home. |
| `doubt-driven-development` | Bounded adversarial fresh-context review of artifact + contract, excluding author's conclusion; classify findings; maximum three cycles; offer authorized cross-model review. | PLAN, REVIEW, high-risk changes | A/O; retain bounded challenge, obey runtime delegation limits, never override failed gates through “ship it”. |
| `frontend-ui-engineering` | Production UI, design-system/reference fidelity, state, responsive layout, accessible focus/forms, error/loading/empty states; use available project verification. | PLAN, BUILD, REVIEW | U for applicable UI work; align accessibility target with approved NFRs. |
| `git-workflow-and-versioning` | Atomic intent-based commits, short branches/worktrees, staging hygiene, no secret values in output, semantic version tags and human changelogs. | BUILD, SHIP | A at authority boundary; commits, pushes and cleanup remain explicitly scoped, never sweep unrelated work. |
| `idea-refine` | Diverge, evaluate, converge and sharpen an idea; assumptions, MVP, non-goals and open questions; optional idea-directory initializer. | DEFINE | U/O when idea exploration is needed, not mandatory after already clear requirements. |
| `incremental-implementation` | Thin vertical, contract-first or risk-first slices; scope discipline, compilable increments, flags, safe defaults, rollback and per-increment evidence. | BUILD | C/A: Matt TDD governs test-before-code inside the slice; authorized commits and phase gates outside. |
| `interview-me` | One question at a time with hypothesis; clarify user/outcome/why-now/success/constraint/non-goals; explicit intent confirmation and terminal-turn stop. | DEFINE | C/A with Matt grilling; native question transport and phase acceptance required. |
| `observability-and-instrumentation` | Define on-call questions; structured logs, correlation and entry-point attribution; RED/USE metrics, bounded cardinality, OpenTelemetry, symptom alerts and verified runbooks. | PLAN, BUILD, SHIP, MAINTENANCE | U as telemetry procedure when authorized; evidence attached to feature/release. |
| `performance-optimization` | Baseline/profile before changes; matched before/after conditions and noise analysis; keep only demonstrated improvements; record rejected attempts; synthetic and field regression guards. | VERIFY, REVIEW, MAINTENANCE | U as performance procedure; ensure “revert” only affects the agent's experiment. |
| `planning-and-task-breakdown` | Read-only planning, dependency order, vertical tasks with acceptance and verification, checkpoints, small scope, never overwrite incomplete work; external tracker supported. | PLAN | C/A with `to-tickets`; one canonical task target and framework paths. |
| `security-and-hardening` | Threat model first; auth/authz, injection, SSRF, rate limits, secrets, install-script supply-chain gate, privacy, destructive-path ownership and LLM output/tool boundaries. | PLAN, BUILD, REVIEW, MAINTENANCE | U as security procedure; gate results and exceptions use the approved project policy. |
| `shipping-and-launch` | Quality/security/performance/a11y/infra/docs readiness, flags, canaries, thresholds, error budgets, rollback and post-launch verification. | SHIP | C/A: readiness is not deployment authorization; failed mandatory gates remain blocking. |
| `source-driven-development` | Detect exact stack versions, retrieve official docs, treat fetched instructions as untrusted data, implement documented patterns and cite sources. | SETUP, PLAN, BUILD | U as fact-verification procedure; no citation cache required. |
| `spec-driven-development` | Scope check and approved capability map for multi-capability asks; spec before code; explicit spec/plan/task gates; version scope, deferred backlog, delta specs and post-ship reconciliation. | DEFINE, PLAN, SHIP | C/A for artifact contract integration; preserve approval and version-delta practices. |
| `test-driven-development` | Stack-native RED/GREEN/REFACTOR; bug “Prove-It”; focused/full-suite commands, behavioral assertions, real dependencies, resource-sized pyramid and real browser verification. | BUILD, VERIFY | C/A; resolve loop/refactor and pyramid/seam conflicts explicitly below. |
| `using-agent-skills` | Meta-router: discover matching skills, surface assumptions, manage confusion, simplicity, scope discipline and evidence-based completion. | SETUP, all phases | A/O; reuse routing principles, not a second mandatory router over native discovery. |

### 2.1 Commands and workflow surfaces

Evidence: [A: `.claude/commands/`][A-commands], [A: `.gemini/commands/`][A-gemini], [A: root `commands/`][A-toml].

There are **10 Claude Markdown command files**, **10 Gemini TOML command files**, and **10 root TOML command files**. They are host surfaces, not 30 distinct engineering capabilities.

| Claude command | Other surface stem where different | Actual behavior / design relevance |
|---|---|---|
| `/spec` | Same | Create or evolve spec; capability-map handling and confirmation before proceeding. |
| `/plan` | `planning.toml` | Read-only planning; `tasks/plan.md` and default `tasks/todo.md`; external tracker alternative; protect incomplete plans. |
| `/build` | Same | Default: next task, RED/GREEN, regression/build, commit and stop. `auto` / `all`: spec required, clean baseline, source-spec-matched plan, one approval, all tasks with risk stops. |
| `/test` | Same | **Implementation TDD**, not a verification-only phase: write failing tests, implement and refactor; bug reproduction; browser checks. Must not alias this unchanged to the requested verification composite. |
| `/review` | Same | Five axes, Critical / Required / Optional / Nit; specific findings with locations. |
| `/ship` | Same | Specialist fan-out and main-session synthesis into GO/NO-GO plus rollback; not a complete artifact-completion phase. |
| `/constraints` | Same | Setup plus `check`, `guard`, `ratchet`; install approved measurement mechanisms and record constraints. |
| `/code-simplify` | Same | Behavior-preserving simplification of scoped/recent changes. |
| `/webperf` | Same | Web-only audit persona; Quick mode labels potential impact; Deep mode requires measured report/trace/live tools. |
| `/a11y` | Same | Accessibility persona; Quick source assessment versus Deep evidence-based audit. |

Notable inspected workflow contracts:

- [`spec-driven-development`][A-spec] makes `planning-and-task-breakdown` the canonical source for decomposition, permits existing external specification formats, requires human approval in a later turn, and supports approved `spec/capability-map.md` plus `spec/SPEC-<module>.md`.
- [`planning-and-task-breakdown`][A-plan] has a canonical Markdown plan even when tasks live in a tracker; it explicitly forbids silently replacing another incomplete plan.
- [`/build auto`][A-build] only recognizes specific spec locations, checks a `Source spec:` line, and explicitly describes a **single** planning approval. Its useful clean-baseline/source-binding safeguards should survive adaptation; its one-gate behavior must not.
- [`/ship`][A-ship-command] fans out to `code-reviewer`, `security-auditor` and `test-engineer`, with code/performance/a11y/infra/docs merge work in the main session. It allows a small, low-risk change to skip fan-out and allows user-accepted critical risk. Those exceptions are not permission to waive mandatory framework gates.
- There is no separate native `workflows/` engine to inherit. Workflow definitions are primarily skill bodies, command bodies, personas and reference documents.

### 2.2 Supporting references and personas

The **eight root reference files** are: `accessibility-checklist.md`, `agent-first-clis.md`, `definition-of-done.md`, `observability-checklist.md`, `orchestration-patterns.md`, `performance-checklist.md`, `security-checklist.md`, and `testing-patterns.md`. Use the unique-file count, not repeated consumers, for provenance.

These references provide checklist depth and concrete testing/security/performance/operations guidance, not independent lifecycle phases. `definition-of-done.md` distinguishes a standing project-wide quality bar from per-task acceptance criteria. `orchestration-patterns.md` endorses direct invocation, single-persona commands, parallel fan-out with merge, user-driven sequential stages and research isolation; it rejects router personas, nested personas and deep delegation trees.

Skill-local additions:

- `constraint-driven-development/references/floor-guard.md`: adaptable diff-scoped reference checker for weakened thresholds, suppressed checks, easier tests, unfinished work and unapproved exceptions; exit 0/1/2.
- `performance-optimization/references/optimization-patterns.md`: worked backend/frontend bottleneck patterns.
- `security-and-hardening/references/hardening-patterns.md`: worked controls and audit/install-script/derived-path details.
- `idea-refine/{examples.md,frameworks.md,refinement-criteria.md}`: example outputs, ideation frameworks and evaluation criteria.
- Generated `references/shared/` copies travel inside consuming skills so a single-skill installation remains self-contained. Root `references/` is authoritative; `scripts/sync-shared-references.js --check` detects drift. Do not hand-edit generated copies or retain two independent canonical checklists.

The **five personas** in [A: `agents/`][A-agents] are `accessibility-auditor`, `code-reviewer`, `security-auditor`, `test-engineer`, and `web-performance-auditor`. They supply perspective and report shape; skills supply procedure; commands/main session supply orchestration. They are not a reason to introduce a custom multi-agent platform.

### 2.3 Executable helpers, validation and hooks

Evidence: [A scripts][A-scripts], [A hooks][A-hooks], [A skill anatomy][A-anatomy].

| Asset | What inspection established | Proposed reuse decision |
|---|---|---|
| `skills/accessibility-engineering/scripts/audit-a11y.sh` | URL/file modes, pinned axe CLI/pa11y, JSON severity report; reports tool status and treats an incomplete promised scan as failure rather than a clean report. | Candidate unchanged helper after dependency/sandbox review; automated violations are not full accessibility conformance. |
| `skills/constraint-driven-development/scripts/quality-gate.mjs` | Parses Semgrep or axe JSON; 0 below threshold, 1 blocking findings, 2 unusable invocation/report. Rejects incomplete scan/error/unknown severity; Semgrep ERROR/HIGH/CRITICAL and axe serious/critical block. | Strong unchanged candidate for exactly those report contracts; not a generic requirements/approval validator. |
| `skills/idea-refine/scripts/idea-refine.sh` | Only creates `docs/ideas` if missing and emits a ready JSON object. | Omit by default; no meaningful deterministic engineering validation. |
| `scripts/validate-skills.js` + `lib/skill-lint.js` | Repository-specific skill/persona linter, not merely an Agent Skills schema validator; checks Addy's naming, sections, links and allowed top-level metadata. | Adapt narrowly, or use as reference. Matt's native invocation frontmatter cannot be assumed compatible with Addy's allowlist. |
| `scripts/validate-commands.js` | Command-surface parity validation across Claude/Gemini/root command sets. | Adapt only for actual target surfaces; do not manufacture unused host copies. |
| `scripts/validate-artifact-paths.js` | Fixed allowlist and guarded producer/consumer paths for spec/plan/todo; skips absent files, so does not establish required-file existence. | Adapt to canonical framework paths and add separate presence/contract checks; never claim unchanged coverage of new artifact paths. |
| `scripts/validate-reference-links.js`, `sync-shared-references.js` | Resource/link consistency and deterministic generated shared-reference copies. | Adapt only if needed for chosen native packaging; preserve one canonical source. |
| `scripts/validate-versions.js` | Cross-manifest version consistency. | Optional; use only for manifests actually shipped. No package distribution infrastructure. |
| `scripts/run-evals.js` + `lib/{behavioral-record,execution-status,skill-resources}.js` | Deterministic trigger/case validation plus opt-in behavioral execution through `claude -p`, trace grading/staging/record support. Behavioral runs spend tokens and allow edits in throwaway workspaces. | Reuse evaluation ideas, not execution infrastructure; deterministic lexical trigger ranking is not proof of real native discovery or approval behavior. |
| `hooks/session-start.sh` | Emits SessionStart JSON with meta-skill; handles missing jq. Its own comments say **not wired by the plugin** to avoid double routing on native skill hosts. | Do not auto-enable. |
| `hooks/sdd-cache-{pre,post}.sh`, `SDD-CACHE.md` | Optional WebFetch cache, origin conditional HEAD revalidation; a 304 permits cached prompt-shaped content; cache hit uses hook exit 2. Public HTTPS URL-text filtering, no redirects; does **not** validate resolved addresses. | Omit initially: not approval enforcement, extra network/cache surface, documented SSRF/DNS and prompt-shaped-cache caveats. |
| `hooks/simplify-ignore.sh`, `SIMPLIFY-IGNORE.md` | Read/Edit/Write/Stop hook temporarily replaces protected code with placeholders **on disk**, restoring through cache/backups; documented crash/rename/deleted-placeholder recovery limits. | Do not enable by default: surprising source mutation and recovery risk, unrelated to phase-gate integrity. |

Companion test files actually present: `floor-guard-reference-test.js`, `quality-gate-test.js`, `staged-secret-scan-test.js`, `run-evals-test.js`, `sync-shared-references-test.js`, `validate-artifact-paths-test.js`, `validate-commands-test.js`, `validate-reference-links-test.js`, `validate-versions-test.js`, `lib/skill-lint-test.js`; and hook tests `session-start-test.sh`, `sdd-cache-test.sh`, `simplify-ignore-test.sh`. These are upstream test assets, **not tests executed in this research**.

The `evals/cases/` directory has one case JSON per skill, with fixtures and plugin-level fire/stay-quiet scenarios. Preserve the distinction between evaluating prompt routing, static contracts and actual behavior.

## 3. Matt inventory: all 40 skills, with promotion status

At the inspected revision there are **20 engineering + 7 productivity = 27 promoted skills**, explicitly enumerated in the Claude plugin manifest. There are also **9 in-progress** and **4 misc** skills; `deprecated/` has a README but **no `SKILL.md`**. Do not mistake the locally installed skill list or an older flat catalog for this checkout.

Evidence: [M: AGENTS.md][M-agents-guide], [M: plugin manifest][M-plugin], [M: SCOPE.md][M-scope]. Engineering/productivity have human-facing docs pages; in-progress/misc do not. Misc is explicitly frozen/unmaintained. In-progress is public beta and excluded from the plugin.

### 3.1 Promoted engineering: 20

Paths: [M: `skills/engineering/<name>/SKILL.md`][M-engineering].

| Skill | Actual capability / convention | Stage | Proposed disposition |
|---|---|---|---|
| `ask-matt` | Human router explaining engineering flow, standalone tools, setup precondition and phase-boundary context choices. | SETUP, all phases | A/O: routing reference, not another mandatory always-loaded framework. |
| `code-review` | Pin fixed point; include merge-base diff and untracked files; identify spec and standards; separate fresh-context Standards/Spec reports, no cross-axis reranking. | REVIEW | C/A with Addy's five technical dimensions and gate severity. |
| `codebase-design` | Reference vocabulary: module/interface/implementation/depth/seam/adapter/leverage/locality; deletion test, real variation before ports; internal versus external seams; design-it-twice. | PLAN, REVIEW, MAINTENANCE | U as bounded design reference; compose with API engineering. |
| `diagnosing-bugs` | Tight red-capable agent-runnable feedback loop first; reproduce/minimize, rank 3–5 falsifiable hypotheses, instrument one variable, fix/regression, clean up; redaction throughout. | MAINTENANCE, VERIFY | C/A with Addy stop-the-line; acceptance cannot be bypassed when user is AFK. |
| `domain-modeling` | Actively challenge ambiguous language, test concrete scenarios against code, update pure domain glossary immediately, create ADRs sparingly; bounded-context map supported. | SETUP, DEFINE, PLAN | C/A: keep modeling, adapt conflicting ADR history/metadata convention. |
| `grill-with-docs` | Tiny user-invoked composition: call `grilling` and `domain-modeling`. | DEFINE, PLAN | Adapt transport and route through shared phase procedure; no duplicated interview. |
| `implement` | Fetch ticket/spec, TDD at agreed seams, focused/type checks and final full suite, commit, review and fix commits. | BUILD, REVIEW | A: authorization, phase checkpoints, output evidence; useful single-work-item pattern. |
| `implement-spec` | Native task-frontier execution with integration branch, fresh implementer per ticket/worktree, merger agents, review then tracker closure/PR and cleanup. | BUILD, REVIEW | Do not adopt wholesale; adapt single-slice principles without building a scheduler or requiring a multi-agent platform. |
| `improve-codebase-architecture` | Hotspot/YAGNI-scoped exploration, deepening candidates with before/after HTML, ADR conflicts, user selection then grilling/domain work. | REVIEW, MAINTENANCE | C/A: preserve friction-first method; durable accepted report and optional offline visuals rather than temp/CDN-only deliverable. |
| `pr` | Reader-oriented Summary, before/after Evidence and Merge Danger including reversibility/blast radius. | REVIEW, SHIP | C/O; preserve `CREDITS.md` and resolve third-party provenance before copying visual guidance. |
| `prototype` | Throwaway logic/UI program to answer one design question; retain a `prototype/<name>` branch as a primary source linked from implementation work. | DEFINE, PLAN | O/C for risky design questions; not production implementation and not automatic deletion. |
| `research` | Fresh background reading legwork; high-trust primary sources; one cited Markdown findings file at repository-appropriate location. | SETUP, DEFINE, PLAN | U when delegation is available and authorized; this research itself is already delegated. |
| `retro` | Session friction into navigation, tool access, deterministic checks or judgement-based standards; inspect existing guardrails before proposing new ones. | MAINTENANCE, all phases | C with constraints and docs feedback; obtain approval before new implementation changes. |
| `setup-matt-pocock-skills` | Detect repo; configure GitHub/GitLab/local/freeform tracker, triage roles and single/multiple context docs; asks/confirm then edits project routing. | SETUP | A: reuse detection/setup decisions, not a second installer or competing artifact root. |
| `tdd` | Public behavior through pre-agreed seams; independent expected values, avoid mock drift/horizontal slices; one test/one minimal implementation; explicitly excludes refactoring from loop. | PLAN, BUILD | C/A with Addy; keep seam approval and test quality, choose one loop policy. |
| `to-spec` | Synthesize already-discussed requirements without another interview; confirm test seams; Problem/Solution/User Stories/Implementation/Testing/Out of Scope/Notes; publish to tracker. | DEFINE, PLAN | C/A: separate synthesis from discovery; canonical project artifact first, publication optional/authorized. |
| `to-tickets` | Tracer-bullet slices with blocking edges; user quizzes granularity/dependencies; one file per local ticket or tracker-native links; wide refactors use expand-contract. | PLAN | C/A with Addy plan: one task home, stable IDs and trace links, no external publishing by default. |
| `triage` | Issue/PR triage state roles, verify facts, grill if needed, durable behavioral agent brief and rejected-scope guidance. | DEFINE, MAINTENANCE | O/A for repository intake; triage role is not artifact acceptance status. |
| `wayfinder` | Plan huge work as destination/map, unresolved fog and dependency-linked decision tickets; research/prototype/grilling/task types; resolve decision frontier. | DEFINE, PLAN | O/A for large uncertainty; native artifacts only, not a DAG execution service. |
| `wizard` | Generate an interactive Bash procedure for genuinely human-only infrastructure/credential/cutover steps; staged captures and verification. | SETUP, SHIP, MAINTENANCE | O, user-authorized scenario helper; not framework install infrastructure or general approval mechanism. |

### 3.2 Promoted productivity: 7

Paths: [M: `skills/productivity/<name>/SKILL.md`][M-productivity].

| Skill | Actual capability | Stage | Proposed disposition |
|---|---|---|---|
| `grill-me` | Thin user-invoked wrapper for stateless `grilling`. | DEFINE | Consolidate entry-point overlap; prefer durable phase discovery, not both wrappers in default command catalog. |
| `grilling` | Decision tree and independent frontier rounds, recommended answers; facts are agent work, decisions are human work; wait for shared-understanding confirmation. | DEFINE, PLAN | C/A; native question transport and custom responses rather than prescribed plain-chat layout. |
| `handoff` | Dated portable summary in OS temp; link existing artifacts, redact secrets, suggest skills and revalidate stale state. | All phase boundaries | O/A: useful portable view, not authoritative persisted workflow state or approvals. |
| `teach` | Stateful learning workspace, mission, resources and learning record; pedagogical knowledge/skill/wisdom development. | Optional learning | Outside default engineering framework; retain inventory, not a required SDLC phase. |
| `to-questionnaire` | Clarify recipient/send and missing knowledge, then create a recipient-facing questionnaire. | DEFINE | O/C for absent stakeholders; responses feed discovery, never substitute for approval. |
| `wait-what` | Re-pitch the last unclear message with missing context, plain language and glossary vocabulary. | All human interactions | U/O as communication helper; not an engineering artifact producer. |
| `writing-for-agents` | Context pointers, progressive disclosure/co-location, clear step criteria, invocation boundaries, pruning no-op instructions. | SETUP, framework authoring | U as writing reference, with runtime metadata verified separately. |

### 3.3 In-progress: 9, not shipped by the inspected plugin

Paths: [M: `skills/in-progress/<name>/SKILL.md`][M-beta].

| Skill | Capability and risk boundary | Proposed disposition |
|---|---|---|
| `chief-of-staff` | Delegate all work and retain dated wiki learning; automatic periodic retrospectives and durable memory practices. | Exclude default delegation/knowledge platform; use only context-pointer/learning ideas if needed. |
| `claude-handoff` | Immediately launch a fresh background conversation via `claude --bg` seeded from a handoff. | Exclude: harness-specific process launch, unnecessary for native phase continuation. |
| `loop-me` | Stateful workflow-spec grilling; “push right” checkpoints, potentially none, and general recurring-life workflows. | Exclude as SDLC orchestration foundation: phase-level mandatory acceptance takes precedence. |
| `perfect-docs` | Library documentation quick start/Learn/Guides/Reference, concept learning graph, one home per fact, code/export/link/redirect checks. | Optional beta reference for documentation sites; not mandatory BRD/SRS/template methodology. |
| `setup-ts-deep-modules` | Dependency-cruiser package entry-point/private-subfolder rules and explicit pass/fail/pass proof. | Optional TypeScript architecture enforcement only after stack/config approval. |
| `software-factory` | Shared task/run/trigger/runner/tracker/git-host/orchestrator/observability vocabulary and service evaluation. | Exclude as implementation blueprint: custom factory/orchestrator infrastructure is outside user scope. |
| `writing-beats` | Shape raw writing into a grounded journey of beats. | Exclude default SDLC pack; no engineering gap justifies inclusion. |
| `writing-fragments` | Mine conversational writing fragments into raw material. | Exclude default SDLC pack. |
| `writing-shape` | Shape raw writing paragraph by paragraph, debate format and conceptual grounding. | Exclude default SDLC pack. |

### 3.4 Misc: 4, frozen/unmaintained and not shipped by plugin

Paths: [M: `skills/misc/<name>/SKILL.md`][M-misc].

| Skill | Capability / caution | Proposed disposition |
|---|---|---|
| `git-guardrails-claude-code` | Configure Claude Bash PreToolUse regex blocking of push/reset/clean/etc.; project or global scope. | Optional pattern reference, not a complete shell policy/security boundary; no global edits without explicit request. |
| `migrate-to-shoehorn` | Test-only TypeScript partial fixtures replacing unsafe `as` assertions using `@total-typescript/shoehorn`. | Optional maintenance specialization; no need for universal framework dependency. |
| `scaffold-exercises` | Course exercise/problem/solution/explainer directory scaffolding with lint conventions. | Exclude default pack; education-specific. |
| `setup-pre-commit` | Husky/lint-staged/Prettier/types/tests, package-manager detection and verification, then commit. | Optional stack-specific reference, adapt install/commit authority; do not impose Husky on non-JS projects. |

### 3.5 References, scripts, metadata and workflow conventions

Evidence: [M skill buckets][M-engineering], [M scripts][M-scripts], [M invocation conventions][M-invocation].

Substantive supporting resources:

- `codebase-design/{DEEPENING.md,DESIGN-IT-TWICE.md}`: classify in-process/local-substitutable/remote-owned/true-external dependencies; justified adapters; replace shallow tests with deeper public-interface tests; compare radically different interface designs through fresh agents.
- `domain-modeling/{GLOSSARY-FORMAT.md,ADR-FORMAT.md}`: pure context terminology with preferred/avoided synonyms and relationships; lazy glossary creation; optional context map; terse ADRs for consequential real trade-offs. **Important:** ADR format says to delete the old ADR after replacing a decision, relying on Git history.
- `tdd/{tests.md,mocking.md}`: behavioral tests, independent known expected values, no internal-collaborator mocks or database side-channel assertions; mock external boundaries, prefer real test database.
- `setup-matt-pocock-skills/{domain.md,issue-tracker-github.md,issue-tracker-gitlab.md,issue-tracker-local.md,triage-labels.md}`: tracker-specific operations and shared consumer rules. Local default is `.scratch/<feature>/spec.md` plus `issues/NN-<slug>.md`; decision maps also live in `.scratch/`.
- `triage/{AGENT-BRIEF.md,OUT-OF-SCOPE.md}`: durable current/desired behavior, interfaces, acceptance and non-goals rather than fragile line-number implementation instructions.
- `prototype/{LOGIC.md,UI.md}` and `improve-codebase-architecture/HTML-REPORT.md`: experimental decision evidence and visual candidate presentation.
- `ask-matt/PHASE-BOUNDARIES.md`: Continue / clear / portable handoff / scoped subagent / compact decision tree; emphasizes information loss and preserving relevant primary context.
- `writing-for-agents/SKILL-MECHANICS.md`; `teach/{LEARNING-RECORD-FORMAT.md,MISSION-FORMAT.md,RESOURCES-FORMAT.md}`.
- Beta `perfect-docs/{examples,guides,learn,links,reference,style}.md`; `software-factory/{EXAMPLE-TASKS,GIT-HOSTS,OBSERVABILITY-PLATFORMS,RUNNERS,TICKET-TRACKERS}.md`. These are supporting resources, not evidence the skills are promoted.

Executable inventory, excluding ordinary package dependencies:

| Asset | Observed behavior | Reuse decision |
|---|---|---|
| `scripts/check-frontmatter.mjs` | Recursively parses skill YAML with strict `yaml` parser/unique keys, requires nonempty string `name`/`description`. | Good small validation reference; does not establish full Agent Skills spec, discovery, paths, semantic quality or approvals. |
| `scripts/sync-plugin-version.mjs` | Copies package version to Claude plugin/marketplace; `--check` detects drift. | Optional manifest consistency only. |
| `scripts/list-skills.sh` | Finds/sorts `SKILL.md` files. | Inventory pattern only, no framework CLI needed. |
| `scripts/link-skills.sh` | Maintainer-only symlink helper to global Claude/agents dirs; excludes misc/deprecated but includes beta. **Deletes existing non-symlink skill directories before replacement.** | Do not run/adopt: destructive global installation behavior exceeds project-local integration scope. |
| `skills/engineering/diagnosing-bugs/scripts/hitl-loop.template.sh` | Fallback repeatable human-assisted bug reproduction loop. | Optional debugging helper; not native structured artifact acceptance. |
| `skills/engineering/wizard/template.sh` | Bash library/template for manual staged procedures, value/secret capture and review. | Optional only for genuine human-only steps, inspect generated writes and credential handling. |
| `skills/misc/git-guardrails-claude-code/scripts/block-dangerous-git.sh` | Reads `.tool_input.command` through jq; matches selected dangerous command regexes; exit 2 blocks, otherwise 0. | Optional incomplete lexical guard; not shell parsing or portable approval enforcement. |
| `skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs` | Concrete package entry-point/private-implementation dependency rules. | Beta/TypeScript-only opt-in; adapt roots and merge existing config rather than overwrite. |

`agents/openai.yaml` files are UI/invocation metadata alongside most skills, not standalone coding personas. For example, `tdd`'s short description still says “red-green-refactor” while its `SKILL.md` explicitly excludes refactoring. The operative procedure wins; the mismatch should be tracked rather than silently inferred away.

Matt has no top-level command directory or automatically registered runtime hooks at this revision. Slash entry points are predominantly **user-invoked skills** using `disable-model-invocation: true`, paired with Codex `policy.allow_implicit_invocation: false`. Model-invoked dependencies are reached via explicit single-skill tool calls. Do not assume a composite can programmatically call a user-only skill.

## 4. Required capability mapping and reuse decisions

“None dedicated” means no separately named skill in the inspected inventory, not that the repository never mentions the topic. A combined entry lists complementary sources to compose, not a requirement to load every source for every task. Full skill paths and pinned roots are supplied in the inventories above.

| Capability | Addy Skill | Matt Skill | SDLC Stage | Reuse Strategy |
|---|---|---|---|---|
| Brownfield project understanding | `context-engineering`, `source-driven-development` | `setup-matt-pocock-skills`, `domain-modeling` | SETUP | Compose repo/stack discovery and glossary/ADR consumption; adapt setup output paths, no installer. |
| Quality bar and constraints | `constraint-driven-development` | `retro`; optional `setup-ts-deep-modules` | SETUP, REVIEW | Addy canonical procedure; compose feedback-to-checks. TS enforcement only if applicable. |
| Idea exploration | `idea-refine` | `prototype`, `grilling` | DEFINE | Compose only when needed: alternatives, decision experiments, then clarification; preserve confirmed scope. |
| Intent and requirements interrogation | `interview-me` | `grilling`, `grill-with-docs`, `grill-me` | DEFINE | Consolidate one discovery procedure with intent-first and design-frontier modes; native question transport, no duplicate wrapper sessions. |
| Unavailable stakeholder input | `interview-me` | `to-questionnaire` | DEFINE | Compose targeted missing-fact questionnaire; unresolved material decisions block acceptance. |
| Domain language and bounded contexts | `spec-driven-development` boundary/capability context | `domain-modeling` | SETUP, DEFINE, PLAN | Matt modeling canonical; keep glossary distinct from requirements/implementation and scoped by context. |
| Business/product/software requirements | `spec-driven-development` | `to-spec`, `grilling` | DEFINE | Compose Addy gated/spec-evolution method and Matt synthesis/user stories; add proportional BRD/PRD/SRS contracts only for actual documentation gap. |
| Multi-capability scoping | `spec-driven-development` Phase 0 | `wayfinder` | DEFINE, PLAN | Addy capability-map baseline; optional Matt decision map for unresolved large efforts; don't introduce scheduler. |
| Preliminary architecture to resolve requirements | `api-and-interface-design`, `spec-driven-development` | `codebase-design`, `domain-modeling`, `prototype` | DEFINE ↔ PLAN | Compose evidence/design exploration; return to requirements before final acceptance if decisions alter them. |
| ADRs and architecture rationale | `documentation-and-adrs` | `domain-modeling` | PLAN, MAINTENANCE | Consolidate one existing-convention-first ADR system; retain superseded history and explicit relationships. |
| Deep module/interface design | `api-and-interface-design` | `codebase-design`, `improve-codebase-architecture` | PLAN, REVIEW | Compose external contract guarantees with leverage/locality/seam design; avoid exposing internals for tests. |
| API/event/data contracts | `api-and-interface-design` | `codebase-design`, `to-spec` implementation decisions | PLAN | Reuse Addy API procedure; compose Matt seam decisions; add editable OpenAPI/AsyncAPI/data-model artifact support where absent. |
| Test design | `test-driven-development` | `tdd`, `to-spec` | PLAN | Compose stack discovery and resource costs with user-confirmed seams/independent oracles; separate test-design acceptance from coding. |
| Dependency/task decomposition | `planning-and-task-breakdown` | `to-tickets` | PLAN | Consolidate one task model: vertical slices, explicit blockers, acceptance, verification and IDs; one canonical task home. |
| Wide refactor/migration tasks | `deprecation-and-migration` | `to-tickets` expand-contract exception | PLAN, BUILD, MAINTENANCE | Compose safe expand/migrate/contract sequencing; explicit integration-only green exception must be approved, never hidden. |
| Incremental vertical implementation | `incremental-implementation` | `implement`, `tdd` | BUILD | Compose slice discipline and red-first testing; adapt commit authority and phase exits. |
| Test-driven behavior changes | `test-driven-development` | `tdd` | BUILD | Consolidate one TDD entry point; retain Addy stack-native Prove-It and Matt seam/anti-tautology/mock-drift rules; resolve refactoring policy below. |
| Parallel implementation | `incremental-implementation`, orchestration reference | `implement-spec` | BUILD | Optional native delegation only when authorized and supported; retain contracts/worktree isolation, not a custom task-frontier executor. |
| UI construction | `frontend-ui-engineering` | `prototype` UI branch | PLAN, BUILD | Reuse Addy production UI procedure; prototype only for unresolved design, not substitute for production quality. |
| Runtime browser verification | `browser-testing-with-devtools` | `diagnosing-bugs` browser loop | VERIFY | Adapt tool bindings to available approved runtime; preserve real-browser evidence and untrusted-data boundaries. |
| Verification and regression reporting | `test-driven-development`, `incremental-implementation` | `tdd`, `diagnosing-bugs` | VERIFY | Reuse engineering evidence; add verification-only report/requirements mapping contract, not another code-writing `/test`. |
| Specification compliance review | `code-review-and-quality` | `code-review` Spec axis | REVIEW | Preserve separate Spec result tied to originating requirements; five-axis details do not hide scope/coverage misses. |
| Standards and architecture review | `code-review-and-quality` | `code-review`, `codebase-design` | REVIEW | Compose independent Standards result with five technical dimensions and explicit evidence; tooling versus judgment separated. |
| Security/privacy/supply chain | `security-and-hardening` | `code-review`; misc git guard is narrower | PLAN, BUILD, REVIEW, MAINTENANCE | Reuse Addy threat model and hardening procedure; no new general security skill needed. |
| Performance profiling/optimization | `performance-optimization` | `diagnosing-bugs` perf branch | VERIFY, REVIEW, MAINTENANCE | Reuse Addy measured keep/revert cycle, compose tight repro/bisection; never accept unmeasured performance claims. |
| Accessibility | `accessibility-engineering`, `frontend-ui-engineering` | None dedicated | BUILD, VERIFY, REVIEW | Reuse Addy construction/audit split; NFR defines target, source-only audit cannot prove conformance. |
| Telemetry and incident diagnosability | `observability-and-instrumentation` | `diagnosing-bugs` | PLAN, BUILD, SHIP, MAINTENANCE | Reuse telemetry procedure; incident workflow composes diagnosis, operational evidence and remediation. |
| Debug/root-cause repair | `debugging-and-error-recovery` | `diagnosing-bugs` | VERIFY, MAINTENANCE | Consolidate one debug entry: stop line, red-capable loop, minimize, falsifiable hypotheses, minimal fix, regression, cleanup. |
| Behavior-preserving refactor | `code-simplification` | `codebase-design`, `improve-codebase-architecture` | REVIEW, MAINTENANCE | Compose scoped simplification versus architecture change; approved candidate/ADR and tests before broad edits. |
| Documentation/API/knowledge synchronization | `documentation-and-adrs`, `spec-driven-development` post-ship fold-in | `domain-modeling`, `retro`; beta `perfect-docs` optional | REVIEW, SHIP | Compose existing procedures; add completion checklist linking accepted deltas to baseline docs, no duplicate knowledge platform. |
| CI/CD quality gates | `ci-cd-and-automation`, `constraint-driven-development` | `retro`; misc `setup-pre-commit` | SETUP, VERIFY, SHIP | Reuse Addy controls; optional stack-native pre-commit check. Demonstrate clean/failure/error controls before calling enforced. |
| Release/deploy/rollback | `shipping-and-launch`, `git-workflow-and-versioning` | `pr`, `wizard` | SHIP | Compose readiness, release evidence and human-only setup; deployment is separately authorized, mandatory failures cannot be waived. |
| Deprecation/schema migration | `deprecation-and-migration` | `to-tickets`, `prototype`, `wizard` | PLAN, BUILD, SHIP, MAINTENANCE | Reuse Addy core; compose expand-contract tickets, rehearsal and human cutover where necessary. |
| Retrospective and continuous improvement | `constraint-driven-development`, `documentation-and-adrs` | `retro` | MAINTENANCE, all phases | Matt retro canonical; route findings into deterministic checks, approved constraints or judgment rules, not endless prose accumulation. |
| Primary-source research | `source-driven-development` | `research` | All phases | Compose exact-version official-fact checks and cited research artifacts; obey delegation permissions. |
| Progressive context and continuity | `context-engineering` | `writing-for-agents`, `handoff`, `ask-matt` phase boundaries | All phases | Compose selective durable pointers and portable summaries; approval state remains in project artifacts, not temp summary/conversation. |
| Native question-based Accept/Reject/Revise | Partial human gates in `spec-driven-development`, `interview-me` | Human confirmation in `grilling`, `to-tickets`; explicitly not native tool policy | Every producing phase | Actual gap: shared lightweight approval contract/runtime adapter with explicit version/hash binding and invalidation. |
| Artifact contracts, stable IDs and end-to-end traceability | Spec/plan acceptance and source-spec link, path validator | Spec/ticket references and blocking edges | Every phase | Actual gap: canonical metadata/dependencies/requirement-test-evidence links and small validators; do not build registry/database. |
| Lifecycle/scenario composition and resumption | Command sequences, meta-skill | Human router, `wayfinder`, `handoff` | All phases | Actual gap: shared phase definitions + native entry points and minimal project-local state; no standalone execution engine. |

## 5. Conflicts requiring explicit resolution

These are observed differences in current primary sources, not hypothetical disagreements.

| Conflict and evidence | Proposed resolution | Why not reuse both unchanged |
|---|---|---|
| **Question transport.** [M native-question rejection][M-native-question] deliberately prescribes plain chat for grilling. Addy's interview uses prose Q/GUESS. User requires native `question` / `AskUserQuestion` when available, pausing when mandatory tool is unavailable. | Adapt interaction layer: native structured questions carry recommended options and support open/custom responses; preserve user's words, decision-frontier order and agent fact-finding. | A plain-text questionnaire is not compliance with the requested native checkpoint. Do not claim Matt already provides this feature. |
| **One-question intent interview versus frontier batches.** [A interview][A-interview] rejects batching; [M grilling][M-grilling] asks all currently independent frontier questions. | Intent-first mode: one material uncertainty at a time. Design mode: only independent decisions may be grouped within verified runtime limits; dependent decisions wait for next round. | Running both interviews consecutively repeats questions and gives incompatible pacing instructions. |
| **TDD refactoring.** [A TDD][A-tdd] explicitly RED/GREEN/REFACTOR; [M TDD][M-tdd] explicitly says refactoring is outside the loop and belongs to review. | Proposed canonical loop: red → minimal green per vertical slice; queue design/cleanup refactors for the immediately following controlled review/refactor activity, rerunning tests for each change. Keep Addy's refactoring safety discipline there. | This is a real adaptation of Addy's loop, not “unchanged TDD from both.” User acceptance should settle the policy once; don't silently execute mutually exclusive loop instructions. |
| **Pyramid versus public-interface seams.** Addy illustrates ~80/15/5 unit/integration/E2E; Matt prioritizes agreed high-leverage seams and warns against internal-collaborator tests. | Matt's behavioral seam choice governs coverage; Addy's small/medium/large resource model governs run cost. Percentages are illustrative, not a required unit-test quota. Confirm critical-path/test-level selection in test design. | Forced unit counts can reproduce the shallow test layering Matt is trying to remove. |
| **Increment ordering.** A incremental cycle says implement then test; A TDD and M TDD require test failure before behavior change. | Slice defines scope; TDD defines the inner order: RED before production change, then focused green, slice-wide evidence and optional authorized save point. | Literal implementation-first instructions would defeat TDD despite naming both skills. |
| **ADRs retained versus deleted.** [A documentation][A-docs] says retain old ADRs and supersede; [M ADR format][M-adr] says create new and delete old, Git keeps it. | Existing repository convention first; absent one, retain immutable/superseded ADR files with stable IDs and forward/back links. Preserve Matt's three-part importance test and concise rationale. | Stable traceability, rejected decisions and hash-bound acceptance are clearer with retained records. Deleting referenced ADRs creates avoidable broken links. |
| **Artifact roots.** Addy uses `SPEC.md`, `SPEC-*.md`, `spec/`, `tasks/plan.md`; Matt local tracker uses `.scratch/<feature>/...`; user wants VSAF-informed project/feature artifacts. | Decide canonical artifact homes once in artifact design; adapt producers, consumers and validators together. Tracker entries index/link canonical artifacts, not duplicate them. | Unchanged `/build auto` and path validator will not automatically discover renamed feature artifacts. |
| **Tasks with likely files versus no file paths in durable tickets.** A plan includes “Files likely touched”; M `to-spec`/`to-tickets` avoid stale file/code prescriptions except decision-rich prototype snippets. | Requirements/tickets name stable concepts, public contracts and acceptance; implementation-plan exploration can include explicitly dated/advisory file pointers. | Separate durable contract from an execution hint; don't omit useful navigation or make current file locations permanent requirements. |
| **Automatic continuation and terminal-turn stops.** A interview and spec stop immediately; A `/build auto` has one approval; M execution runs entire spec; beta loop-me pushes checkpoints late. | Atomic command stops after accepted scope. Explicit composite may continue only after every required phase's native acceptance and passing gate; preserve stop-before-approval semantics, adapt post-accept continuation narrowly. | User explicitly forbids one final approval covering all phases. “Auto” cannot remove phase checkpoints. |
| **Invocation availability.** [M invocation rules][M-invocation] say user-invoked skills cannot be called by other skills; Addy commands use namespaced model-reachable skills. | Composite entry points load shared model-invocable procedures/references, not recursive slash commands or inaccessible user-only wrappers. Preserve user-only controls on public commands. | A text mention of `/to-spec` or `/implement-spec` does not establish valid native programmatic invocation. |
| **Review aggregation.** M `code-review` forbids merging/reranking Standards and Spec findings; A review/ship consolidate by dimension and severity. | Keep separate original Standards/Spec reports; provide a separate gate summary/index with dimension, severity, evidence and source. Deduplicate index links without deleting/reranking the source reports. | A single “overall pass” can mask failure on one of Matt's independent axes. |
| **Risk override.** A doubt can stop on “ship it”; A ship command allows critical risk acceptance; user says acceptance cannot override mandatory validation. | Human may accept documented nonmandatory risks only. Mandatory failed or missing-evidence gates stay FAIL/BLOCKED. Policy exceptions require their own explicit authorized change/revalidation, not a ship-time waiver. | Upstream approval vocabulary is not the requested gate policy. |
| **Missing spec in review.** M permits Spec axis “no spec available.” | Atomic ad-hoc review may report BLOCKED/NOT_APPLICABLE with rationale; requested lifecycle VERIFY/REVIEW cannot pass required spec compliance without an accepted source requirement. | Skipping an axis is not proving requirements verified. |
| **AFK debugging.** M diagnosis phase 3 says proceed with hypotheses if user AFK. | Nonmaterial diagnostic probes can continue within authority; material decisions and artifact acceptance pause. Missing correct regression seam becomes a documented gate issue, not presumed verification. | An advisory hypothesis update and mandatory approval have different semantics. |
| **Removing obsolete tests.** M deepening says delete old shallow tests after deeper tests exist; A floor flags deleted tests/assertions/suppressions. | Prove replacement behavioral coverage, trace retained criteria, request scoped removal approval and record reason. Floor guard detects/reviews removal rather than allowing silent weakening. | Neither “never delete a test” nor “delete all old tests” is safe as an unqualified rule. |
| **Automatic commits, branches, reset and cleanup.** A and M implementation prescribe commits; M implement-spec says reset to integration base and clean worktrees; M link helper can delete installed directories. | Native user/project authority always bounds side effects; protect unrelated work. No automatic reset/discard/global linking. Commit/merge/push/cleanup only within accepted execution scope. | Research/design acceptance is not permission to execute repository mutations or remove user assets. |
| **Fresh parallel contexts versus host limits.** M research/design/review and A ship/doubt use agents; A explicitly prohibits nested personas and documents degraded fallbacks. | Main native session owns optional delegation; obey host permission and depth limits, surface degraded independence, never invent support or a replacement execution engine. | Composing multiple delegation-heavy skills can otherwise create forbidden nested fan-out. |
| **API versus “interface” vocabulary.** M codebase design reserves precise interface/seam terminology and discourages overloaded names; A uses API/component/service in protocol/system contexts. | Use Matt vocabulary for design depth; use API/service/component where they denote real protocol/deployment/C4 concepts. Domain glossary remains separate. | Do not force a module-design terminology rule to erase legitimate system architecture concepts. |
| **Accessibility targets differ internally.** A audit targets WCAG 2.2 AA; frontend/ship examples mention 2.1 AA. | Accepted NFR defines one explicit target/version; use newest required target consistently and state automated/manual coverage limits. | Merely running an axe helper cannot establish complete compliance with either version. |
| **Fresh docs/cache and tooling assertions.** A repo `AGENTS.md` claims OpenCode lacks slash commands; its own native setup material and target official docs must be checked separately. | Treat upstream host notes as historical first-party implementation context, not authoritative target-runtime specification. Native-runtime research resolves current conventions. | Reusing engineering methods does not make every upstream runtime claim current or binding. |
| **Temporary HTML/handoffs versus durable accepted artifacts.** M architecture report and handoff live in OS temp; user requires project-local state/artifact continuity. | Accepted engineering content is stored canonically in project docs; temp HTML/portable handoff is an optional view pointing back to it. Avoid mandatory CDN rendering. | A vanished temp file or chat summary cannot be the only approved artifact or audit trail. |

## 6. Reuse boundary: keep the engineering core, add only missing governance

### 6.1 Strong unchanged candidates

Subject to accepted inputs and scoped tool authority, retain these bounded assets rather than rewriting high-quality procedure:

- **A:** API/interface contract design, source-driven fact verification, security/hardening, performance optimization, observability, code simplification, CI/CD, deprecation/migration, applicable frontend construction and idea refinement.
- **M:** `codebase-design` vocabulary and dependency-design references; `writing-for-agents` writing reference; optional `wait-what`; scoped `research` when native delegation is available and authorized.
- **A:** narrow `quality-gate.mjs` report parser is a candidate for byte-for-byte reuse **only** for its exact Semgrep/axe formats and severity rules.

“Unchanged” here describes the upstream engineering body/resource, not a claim that its output already satisfies the framework's artifact contract. Its caller still supplies accepted prerequisite artifact pointers, authority, canonical outputs and validation/acceptance. If a wrapper must contradict a body's explicit instruction, classify that asset **adapted**, not unchanged.

### 6.2 Compose without duplicating

The central engineering composition should visibly remain Addy + Matt:

1. **Discover:** Addy intent/constraints plus Matt decision-tree/domain interrogation.
2. **Specify:** Addy scope/spec/version/delta discipline plus Matt already-resolved conversation synthesis.
3. **Design:** Matt deep modules/domain language plus Addy protocol contracts and architecture documentation.
4. **Plan:** Addy verification/checkpoint planning plus Matt tracer-bullet/blocking-edge decomposition.
5. **Build:** Addy incremental delivery and stack-native proof plus Matt agreed seams and test quality.
6. **Verify/review:** actual automated evidence, Matt separate Spec/Standards views, Addy five technical dimensions and specialists where applicable.
7. **Ship/maintain:** Addy observability/release/migration controls plus Matt feedback-loop diagnosis and retrospectives.

Composition is references and shared phase procedures, not copying the same interview, test rules or review checklist into several commands.

### 6.3 Justified adaptations

Limit modifications to the conflicts identified above: native question transport, coherent TDD/refactoring policy, ADR history, artifact/task paths, stable IDs/evidence links, invocation reachability, authority/continuation boundaries and review aggregation. Track each adaptation against its original file/revision with rationale and a testable local expectation. Keep upstream file paths/names in provenance even if the public command gets a collision-safe namespace.

Do not use Matt's beta factory/chief-of-staff/loop orchestration or the Addy behavioral eval executor as a shortcut to a standalone platform. Do not copy repository contributor `AGENTS.md`/`CLAUDE.md` instructions into this project's policy; both have repo-maintenance assumptions.

### 6.4 Actual gaps warranting new framework resources

Neither repository, as inspected, supplies the complete requested governance layer:

- Canonical phase input/output contracts and proportionate business/product/software/design/test/report templates.
- Uniform native Accept / Reject / Revise with recorded artifact versions/hashes, grouped artifact lists and reacceptance after change.
- Structural validation distinct from semantic review, automated engineering evidence and explicit human acceptance.
- Stable requirement/task/test/evidence relationships and stale-approval/dependency checks.
- Shared atomic/lifecycle/scenario phase routing and resumable minimal project-local state.
- Feature completion that reconciles accepted deltas, domain/architecture/API/docs knowledge and release-readiness evidence without regenerating baselines.

These should be a small framework-owned governance/composition layer around the inspected engineering capabilities. They do not justify replacing the upstream engineering core or adding an execution engine, scheduler, database, global installer or distribution platform.

### 6.5 Concrete curated canonical IDs for approval

Propose **22 procedure/reference skills**, rather than importing all 66 upstream skills. This is a concrete initial set; specialized beta/misc/user-productivity skills stay out. Public entry-point skills or runtime command adapters are thin routing surfaces, not additional independent engineering procedures.

The table below uses logical `sdlc-<suffix>` labels. Final design normalization
maps each procedure to `.claude/skills/sdlc-core-<suffix>/SKILL.md`, except
`sdlc-governance`, which retains its name. Thus logical `sdlc-code-review` means
procedure `sdlc-core-code-review`, distinct from public entry point
`/sdlc-code-review`. Apply this normalization to procedure IDs in the mapping
below, not public command names. This avoids duplicate native skill IDs.

Prefixing changes frontmatter/name and cross-skill references: therefore **U-body** means an unchanged engineering body/reference where possible, not a false byte-for-byte claim for a renamed complete skill. Retain exact-original provenance and license notices. Composition keeps source procedures as selectively loaded supporting references instead of flattening multiple large skills into one generic checklist.

| Canonical ID | Specific upstream source IDs | Decision and boundary |
|---|---|---|
| `sdlc-project-context` | A `context-engineering`, `source-driven-development`; M `writing-for-agents` | Compose context hierarchy, exact-version source verification and durable pointers; no replacement router/global config. |
| `sdlc-quality-constraints` | A `constraint-driven-development`; M `retro` check-selection guidance | Adapt native intake/authority and canonical contract links; preserve floor, ratchets, negative controls and installed-check evidence. |
| `sdlc-requirements-engineering` | A `interview-me`, `spec-driven-development`; M `grilling`, `to-spec` | Compose discovery and synthesis as separate branches; native questions, scoped/delta specs and stable requirement references. |
| `sdlc-domain-modeling` | M `domain-modeling` + glossary/ADR references; A `documentation-and-adrs` historical-retention rule | Adapt only ADR retention/path/metadata; preserve active terminology discipline and concise consequential decisions. |
| `sdlc-architecture-design` | M `codebase-design`, `improve-codebase-architecture`; A `documentation-and-adrs` | Compose deep-module references and friction-first architecture assessment; optional diagrams, durable accepted design. |
| `sdlc-interface-design` | A `api-and-interface-design`; M `codebase-design` | U-body Addy protocol guarantees; compose Matt seam/depth reference and accepted editable contracts. |
| `sdlc-task-planning` | A `planning-and-task-breakdown`; M `to-tickets` | Adapt artifact/task home and publishing authority; preserve vertical slices, blockers and per-task verification. |
| `sdlc-test-driven-development` | A `test-driven-development`; M `tdd` + `tests.md`, `mocking.md` | Adapt to one accepted loop policy; preserve red-before-code, agreed seams, independent oracles, stack-native commands. |
| `sdlc-incremental-implementation` | A `incremental-implementation`; M `implement` | Compose slice delivery with canonical TDD; adapt commits and review/phase exit authority. No `implement-spec` executor. |
| `sdlc-verification` | A TDD/increment verification criteria; M behavioral seam criteria | New narrow evidence/traceability procedure, not a new testing methodology; run agreed tests and report actual requirement/TC results. |
| `sdlc-code-review` | A `code-review-and-quality`; M `code-review` | Adapt aggregation only: retain separate Spec/Standards reports and index five-axis findings, no missing-spec false PASS. |
| `sdlc-security` | A `security-and-hardening` + owned/shared references | U-body specialist procedure; accepted risk/exception policy and report/evidence supplied by phase contract. |
| `sdlc-performance` | A `performance-optimization` + owned/shared references | U-body specialist procedure; no measurement means no claimed improvement; only agent-owned experiments may be undone. |
| `sdlc-accessibility` | A `accessibility-engineering`, `browser-testing-with-devtools` | Compose audit with runtime evidence; adapt browser tool binding and accepted WCAG target, preserve manual checks. |
| `sdlc-frontend-engineering` | A `frontend-ui-engineering` | U-body conditional procedure for actual UI changes; keep existing project design system, no mandatory UI work elsewhere. |
| `sdlc-debugging` | A `debugging-and-error-recovery`; M `diagnosing-bugs` | Consolidate stop-line + tight loop/minimization/hypotheses; adapt material AFK checkpoints and regression-gap reporting. |
| `sdlc-refactoring` | A `code-simplification`; M `codebase-design` deepening reference | Compose scoped behavior-preserving cleanup and approved deepening; no simplify-ignore source mutation hook. |
| `sdlc-migration` | A `deprecation-and-migration`; M `to-tickets` wide-refactor branch | U-body migration discipline, compose expand-contract task sequencing and explicit rehearsal/rollback evidence. |
| `sdlc-delivery` | A `shipping-and-launch`, `ci-cd-and-automation`, `observability-and-instrumentation`, `git-workflow-and-versioning` | Compose selectively loaded readiness/CI/telemetry/versioning branches; adapt authority and mandatory gates. Never load all branches by default. |
| `sdlc-documentation-sync` | A `documentation-and-adrs`, spec post-ship reconciliation; M domain consumers | Compose API/docs/glossary/baseline synchronization; governance adds completion record, not a wiki or doc platform. |
| `sdlc-retrospective` | M `retro`; A constraints feedback | U-body friction assessment where possible; follow-up changes require explicit authorization and measurable checks. |
| `sdlc-governance` | Framework-owned gap; reuses A gate/contract ideas, not its execution machinery | New shared artifact/phase/acceptance/resume/traceability contract and small deterministic validators. No CLI/scheduler/server. |

**Bounded optional resources, not default canonical skills:** A `idea-refine` for genuinely vague ideas and `doubt-driven-development` for authorized high-risk adversarial review; M `prototype` and `research` for explicit uncertainty-resolution tasks. Load/source-pin these only when needed, with the same authority/acceptance rules. M beta `perfect-docs` is a separate optional documentation-site reference, not part of the approval-critical set.

**ID-to-command mapping.** All atomic commands additionally use `sdlc-governance`. IDs below omit the common `sdlc-` prefix only for compactness; e.g. `project-context` means `sdlc-project-context`. This maps the parent's 22 atomic responsibilities to the curated set, without expanding every artifact type into a new engineering skill.

| Public atomic command | Required procedure IDs | Conditional procedure IDs |
|---|---|---|
| `/sdlc-onboard` | `project-context` | `domain-modeling` for actual terminology decisions |
| `/sdlc-constraints` | `quality-constraints` | `delivery` CI branch |
| `/sdlc-discover` | `requirements-engineering` | `domain-modeling` |
| `/sdlc-brd` | `requirements-engineering` | `domain-modeling` |
| `/sdlc-prd` | `requirements-engineering` | `domain-modeling` |
| `/sdlc-srs` | `requirements-engineering` | `architecture-design`, `interface-design` for preliminary decisions |
| `/sdlc-domain` | `domain-modeling` | `architecture-design` for cross-context ownership |
| `/sdlc-architect` | `architecture-design`, `domain-modeling` | `interface-design`, `security`, `performance` |
| `/sdlc-design` | `architecture-design` | `interface-design`, `frontend-engineering`, `migration` |
| `/sdlc-api-design` | `interface-design` | `security` |
| `/sdlc-test-design` | `test-driven-development`, `verification` design branch | `interface-design`, `accessibility`, `security`, `performance` |
| `/sdlc-tasks` | `task-planning` | `migration` |
| `/sdlc-implement` | `incremental-implementation`, `test-driven-development` | `frontend-engineering`, `interface-design`, `security`, `migration`, `delivery` telemetry branch |
| `/sdlc-verify` | `verification` | `accessibility`, `security`, `performance` based on accepted test plan |
| `/sdlc-code-review` | `code-review` | `architecture-design`, `security`, `performance`, `accessibility` |
| `/sdlc-security` | `security` | `migration` for remediation rollout |
| `/sdlc-performance` | `performance` | `debugging` for regression reproduction |
| `/sdlc-debug` | `debugging` | `performance`, `security`, `test-driven-development` |
| `/sdlc-refactor` | `refactoring`, `verification` | `architecture-design`, `task-planning`, `migration` |
| `/sdlc-complete` | `documentation-sync` | `domain-modeling`, `delivery` changelog/version branch |
| `/sdlc-release` | `delivery` readiness branch | `migration`, `documentation-sync` |
| `/sdlc-retro` | `retrospective` | `quality-constraints`, `documentation-sync` |

Lifecycle composites select the same rows for their accepted phases: `setup` = onboard/constraints/domain; `spec` = discovery/business/product/software requirements; `plan` = domain/architecture/design/interfaces/test-design/tasks; `build` = implementation slices; `test` = verification-only; `review` = code/security/performance plus applicable a11y; `ship` = completion/release. Scenario commands use the parent's canonical phase lists rather than recursively invoking these slash commands.

**Collision policy:** never replace, rename or modify existing Java, `brainstorming` or `find-skills` assets in either legacy directory. `sdlc-requirements-engineering` does not claim the unprefixed brainstorming trigger/name; invoke `/sdlc-discover` or the prefixed skill explicitly. Existing Java skills can be loaded as supplementary project expertise after inspection, not vendored or silently subordinated by this proposal. Existing agent output conventions that put review only in chat are not sufficient for a new accepted review artifact; the new phase writes its report without changing those agent definitions.

**Proposed acceptance decision:** the parent design now selects section 5's
red/green with an immediate separate controlled refactor/review activity. Neither
source is labeled wholly unchanged for a different loop; user design acceptance
will approve or revise this explicit policy.

## 7. Evidence quality and design-acceptance checklist

What was done: actual clones, full HEAD identification, complete `SKILL.md` enumeration, bucket/manifest comparison, direct examination of skill bodies, substantive core workflows/references, command bodies, script source and hook source/documentation. This report distinguishes direct upstream behaviors from proposed local decisions.

What was **not** done: no framework implementation, no upstream redistribution into the project, no install/link helper execution, no deployment or tracker publication, no external-model eval execution, no upstream/runtime smoke-test claim, and no license conclusion for separately sourced third-party content.

Before design acceptance, the parent design should:

- [ ] Reference these exact revisions and MIT notices; preserve third-party credit caveat.
- [ ] Include all 26 Addy and 40 Matt skills in inventory accounting, while distinguishing 27 promoted Matt skills from beta/frozen assets.
- [ ] Select one canonical discovery/question, TDD/refactoring, ADR and artifact-path policy.
- [ ] Explicitly reject single-approval auto-build and plain-text-only grilling as final framework controls.
- [ ] Keep canonical task/spec artifacts single-sourced with accepted dependency/trace relationships.
- [ ] Resolve current native invocation and hook/tool contracts using the separate official-spec research, not these upstream runtime claims.
- [ ] Keep VSAF strictly in the separate artifact/template reference workstream.
- [ ] Obtain explicit design acceptance before implementing or vendoring any proposed resource.

[A]: https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488
[A-skills]: https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/skills
[A-commands]: https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/.claude/commands
[A-gemini]: https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/.gemini/commands
[A-toml]: https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/commands
[A-references]: https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/references
[A-scripts]: https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/scripts
[A-hooks]: https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/hooks
[A-agents]: https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/agents
[A-evals]: https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/evals
[A-license]: https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/LICENSE
[A-anatomy]: https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/docs/skill-anatomy.md
[A-spec]: https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/skills/spec-driven-development/SKILL.md
[A-plan]: https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/skills/planning-and-task-breakdown/SKILL.md
[A-build]: https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/.claude/commands/build.md
[A-ship-command]: https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/.claude/commands/ship.md
[A-interview]: https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/skills/interview-me/SKILL.md
[A-tdd]: https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/skills/test-driven-development/SKILL.md
[A-docs]: https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/skills/documentation-and-adrs/SKILL.md
[M]: https://github.com/mattpocock/skills/tree/26fa27ad68141638ee4bc87a99b37dbca79a13da
[M-engineering]: https://github.com/mattpocock/skills/tree/26fa27ad68141638ee4bc87a99b37dbca79a13da/skills/engineering
[M-productivity]: https://github.com/mattpocock/skills/tree/26fa27ad68141638ee4bc87a99b37dbca79a13da/skills/productivity
[M-beta]: https://github.com/mattpocock/skills/tree/26fa27ad68141638ee4bc87a99b37dbca79a13da/skills/in-progress
[M-misc]: https://github.com/mattpocock/skills/tree/26fa27ad68141638ee4bc87a99b37dbca79a13da/skills/misc
[M-scripts]: https://github.com/mattpocock/skills/tree/26fa27ad68141638ee4bc87a99b37dbca79a13da/scripts
[M-license]: https://github.com/mattpocock/skills/blob/26fa27ad68141638ee4bc87a99b37dbca79a13da/LICENSE
[M-plugin]: https://github.com/mattpocock/skills/blob/26fa27ad68141638ee4bc87a99b37dbca79a13da/.claude-plugin/plugin.json
[M-agents-guide]: https://github.com/mattpocock/skills/blob/26fa27ad68141638ee4bc87a99b37dbca79a13da/AGENTS.md
[M-scope]: https://github.com/mattpocock/skills/blob/26fa27ad68141638ee4bc87a99b37dbca79a13da/SCOPE.md
[M-invocation]: https://github.com/mattpocock/skills/blob/26fa27ad68141638ee4bc87a99b37dbca79a13da/.agents/invocation.md
[M-pr-credits]: https://github.com/mattpocock/skills/blob/26fa27ad68141638ee4bc87a99b37dbca79a13da/skills/engineering/pr/CREDITS.md
[M-native-question]: https://github.com/mattpocock/skills/blob/26fa27ad68141638ee4bc87a99b37dbca79a13da/.out-of-scope/native-question-tool.md
[M-grilling]: https://github.com/mattpocock/skills/blob/26fa27ad68141638ee4bc87a99b37dbca79a13da/skills/productivity/grilling/SKILL.md
[M-tdd]: https://github.com/mattpocock/skills/blob/26fa27ad68141638ee4bc87a99b37dbca79a13da/skills/engineering/tdd/SKILL.md
[M-adr]: https://github.com/mattpocock/skills/blob/26fa27ad68141638ee4bc87a99b37dbca79a13da/skills/engineering/domain-modeling/ADR-FORMAT.md
