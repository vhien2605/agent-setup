# SDLC Skill Framework — thiết kế để phê duyệt

Status: DRAFT. Chưa cho phép triển khai.
Nguồn yêu cầu local: `/home/hvu6582/workflow/yeu-cau.md`.

## 1. Phạm vi và quyết định

Xây skill pack native cho OpenCode V2 và Claude Code, không xây CLI, installer,
execution engine, workflow server, registry hay nền tảng multi-agent.

Engineering core lấy từ Addy Osmani và Matt Pocock; chỉ bổ sung governance,
artifact contracts, acceptance, traceability và deterministic validation.
VSAF chỉ cung cấp tham chiếu tổ chức đầu ra; template mới được viết riêng.

Thiết kế đề xuất:

1. Một nguồn canonical cho skill và phase; adapter native rất mỏng.
2. Public command có tiền tố `sdlc-`, giữ nguyên command/skill hiện có.
3. Mỗi phase tạo artifact có checkpoint riêng, kể cả trong composite.
4. Acceptance gắn SHA-256 của nội dung và dependency snapshot.
5. Validator Python và JSON contracts nhẹ; không điều phối thực thi.
6. Không thêm hooks ban đầu: nêu đúng giới hạn enforcement.
7. Markdown cho tài liệu; JSON cho state, contracts và approval records.
8. Ba profile lightweight / standard / comprehensive, lựa chọn theo rủi ro.

TDD policy thống nhất: **RED → minimal GREEN** theo vertical slice; refactoring
được thực hiện ngay sau slice trong activity review/refactor riêng, có test lại.
Giữ test seams và independent expected values của Matt, stack-native Prove-It của
Addy. Đây là adaptation có chủ đích vì Addy đặt refactor trong loop còn revision
Matt hiện tại tách khỏi loop; không mô tả hai procedure là unchanged đồng thời.

Repo đích theo chỉ đạo bổ sung: `https://github.com/vhien2605/agent-setup`.
Checkout local: `/home/hvu6582/workflow/agent-setup`, branch hiện tại `main`,
baseline `bed552e633b051ba5262549b02c741f97d3e1729`.
Giữ nguyên `.agents/`, `.opencode/agents/`, các skill Java/brainstorming và cấu
hình provider/permission hiện có. Không migrate cấu hình legacy ngoài scope.
Tài liệu thiết kế nằm trong `docs/framework-design/` của repo đích.
Quy tắc dự án cấm sửa agent definitions khi chưa được yêu cầu.

## 2. Evidence và inventories

- [Upstream capabilities, revisions, consolidation](upstream-capabilities.md).
- [VSAF published artifact inventory](vsaf-artifacts.md).
- [Native conventions và environment](native-runtime.md).

Hai inventory upstream và mapping là thành phần của bộ thiết kế này, không phải
chỉ là danh sách link tham khảo. Chỉ vendor các skill đã được chọn và có license
cho phép; giữ license nguyên bản và provenance cho từng file.

## 3. Unified skill catalog

| Nhóm canonical | Trách nhiệm | Chiến lược |
|---|---|---|
| Requirements | Interrogation, discovery, specs, acceptance criteria | Compose requirements/spec practices từ hai upstream |
| Context & constraints | Brownfield context, constraints, standards | Reuse selected Addy skills |
| Domain & architecture | Ubiquitous language, deep modules, ADR, interfaces | Compose Matt modeling/design với Addy architecture |
| Planning | Vertical slices, dependency/task breakdown | Compose, giữ một plan canonical |
| TDD & implementation | Red-green-refactor, incremental changes | Reuse upstream TDD; không viết lại thành generic checklist |
| Verification | Evidence, test strategy, regression | Compose upstream testing + governance traceability |
| Review | Correctness, spec/design, security, performance, accessibility | Load đúng chuyên môn theo scope |
| Maintenance | Root cause, controlled refactor, migrations, incidents | Compose debugging/improvement skills |
| Delivery | CI/CD, release, observability, rollback | Reuse upstream delivery capabilities |
| `sdlc-governance` | Phase contracts, acceptance, resume, validation | New gap skill |

Tên skill upstream cụ thể và quyết định reuse/compose/adapt được ghi ở inventory.
22 procedure/reference skills được chọn ở inventory §6.5 (không import cả 66).
Để tránh trùng procedure ID với public entry-point ID, procedure dùng
`sdlc-core-<suffix>`; ví dụ `sdlc-core-code-review`, `sdlc-core-security`.
Inventory dùng `sdlc-<suffix>` như logical labels trước normalization; mapping
triển khai thêm `core-` cho 21 procedure IDs, riêng shared governance giữ
`sdlc-governance`. Public entry points vẫn `/sdlc-<command>`.
Entry-point skill chỉ route tới workflow; không sao chép các quy trình trên.
Skill chuyên môn được load khi phase cần, không load toàn bộ pack.

## 4. Atomic command catalog và mapping

Tên dưới đây là suffix: `discover` nghĩa là `/sdlc-discover`.
Mọi atomic command nhận `<scope-or-artifact-path> [profile] [focus]`.
Nếu thiếu scope, hỏi bằng native question trước khi ghi artifact.

| Command | Canonical phase | Nhóm skill | Đầu ra chính |
|---|---|---|---|
| onboard | onboarding | Context | Overview, context evidence |
| constraints | constraints | Context & constraints | Constraints, standards |
| discover | discovery | Requirements | Problem, scope, stakeholders, open questions |
| brd | business | Requirements | Objectives, BR, business rules |
| prd | product | Requirements | PR, features, US |
| srs | requirements | Requirements | FR, NFR, UC, acceptance criteria |
| domain | domain | Domain & architecture | Glossary, domain model |
| architect | architecture | Domain & architecture | HLD, ADR |
| design | design | Domain & architecture | LLD, ERD, interactions |
| api-design | interfaces | Domain & architecture | OpenAPI/AsyncAPI when applicable |
| test-design | test-design | Verification | Strategy, TC, acceptance scenarios |
| tasks | planning | Planning | Plan, TASK, dependencies |
| implement | implementation | TDD & implementation | Code, tests, migrations, evidence |
| verify | verification | Verification | Results, report, traceability |
| code-review | code-review | Review | Spec/architecture/code findings |
| security | security | Review | Threats, findings, remediation |
| performance | performance | Review | Baseline, measurements, findings |
| debug | investigation | Maintenance | Reproduction, hypotheses, root cause |
| refactor | refactoring | Maintenance | Approved seam, behavior-preserving change, evidence |
| complete | completion | Delivery | Knowledge/docs synchronization |
| release | release | Delivery | Release readiness, deployment, rollback |
| retro | retrospective | Maintenance | Lessons, follow-up actions |

Giữ 22 atomic entry points vì chúng có thể được gọi độc lập; tài liệu không
đồng nghĩa với mỗi entry point phải tạo một file riêng.

## 5. Composite lifecycle catalog

| Command | Canonical phases theo thứ tự |
|---|---|
| setup | onboarding → constraints → domain (baseline terminology only) |
| spec | discovery → business → product |
| plan | domain → architecture (ADR + epics) → requirements (SRS) → design → interfaces (conditional) → test-design → planning |
| build | implementation (repeat by independently verifiable vertical slice) |
| test | verification |
| review | code-review → security → performance (risk-dependent depth) |
| ship | completion → release |

Theo thứ tự VSAF, architecture (03-adr + 04-epics) luôn chạy trước requirements (05-srs); SRS suy ra từ PRD, ADR và epics. Khi `/plan` phát hiện mâu thuẫn, reopen
requirements, invalidate dependencies, xin duyệt lại; không ép waterfall.

Mỗi phase chỉ hoàn thành khi gate PASS và approval còn hiệu lực.
Composite tiếp tục sau acceptance, không gọi slash command khác.
Atomic dừng sau phase, chỉ đề xuất lệnh tiếp theo.

## 6. Composite scenario catalog

| Command | Workflow | Profile mặc định |
|---|---|---|
| greenfield | setup → spec → plan → build → test → review → ship | comprehensive |
| feature | baseline check → spec delta → plan delta → build → test → review → ship | standard |
| module | feature flow + module interface/boundary assessment | standard |
| enhance | impact analysis → delta requirements/design → test-design → tasks → build → test → review → ship | standard |
| hotfix | investigation → minimal delta spec → test-design → tasks → minimal fix → regression → review → completion → release | lightweight |
| migrate | impact/data analysis → ADR/design → migration/rehearsal/rollback plan → test-design → tasks → build → test → review → ship | standard |
| architecture-change | assessment → ADR/domain → affected requirements/design → test-design → tasks → build → test → review → ship | standard |
| incident | investigation → containment proposal → remediation plan → retrospective | lightweight |

Incident không tự deploy/contain phá huỷ hệ thống. Các thao tác production cần
ủy quyền riêng. Refactoring dùng atomic workflow có các checkpoint investigation/
design proposal, tests, implementation, verification, review; không cần thêm một
scenario command trùng tên. Security remediation và optimization đi qua delta
feature flow với assessment tương ứng.

## 7. Phase input/output matrix và quality gates

Tất cả rows có cùng completion requirement: outputs tồn tại, structural PASS,
semantic review không còn blocker, evidence bắt buộc đạt, user Accept đúng hash.
`next` là candidate; phải kiểm tra inputs thực tế, không chỉ thứ tự.

| Phase | Required inputs | Required outputs | Semantic/evidence gate | Next |
|---|---|---|---|---|
| onboarding | Scope, repository evidence | Overview, context | Greenfield/brownfield và known unknowns rõ | constraints |
| constraints | Context, stakeholder choices | Constraints, standards | Conflicts resolved, quality commands identified | discovery/domain |
| discovery | Context, problem | Discovery | Stakeholders, scope, risks, questions resolved or blocked | business |
| business | Accepted discovery | BRD or business section | Measurable objectives, stable BR IDs | product |
| product | Accepted business scope | PRD, stories | PR/US link BR; exclusions explicit | requirements/architecture |
| requirements | Accepted scope, relevant ADR | SRS/delta | FR/NFR testable; criteria measurable; no unresolved material ambiguity | domain/architecture/design |
| domain | Accepted terminology/scope | Glossary/model | Language and boundaries consistent | architecture |
| architecture | Requirements or preliminary decision brief | HLD/ADR | Alternatives, trade-offs, quality risks | requirements/design |
| design | Accepted requirements/architecture | LLD/diagrams | Interactions, data and failure modes accounted for | interfaces/test-design |
| interfaces | Accepted design | API/event contracts or justified N/A | Errors, compatibility, authorization, versions | test-design |
| test-design | Accepted requirements/design | Strategy, TC | Every in-scope FR/NFR mapped or justified | planning |
| planning | Accepted design/TC | Plan/TASK | Vertical slices, dependencies, validation per task | implementation |
| implementation | Accepted TASK/TC and applicable design | Code/tests/evidence | Real red-green evidence where applicable; typecheck/targeted tests | verification |
| verification | Implementation, TC, requirements | Test report, traceability | Required tests/build/typecheck real and passing | code-review |
| code-review | Diff, spec, architecture, results | Review findings | No unresolved blocking findings | security/performance/completion |
| security | Context/threat surface/diff | Security report | Blocking issues remediated, evidence rerun | performance/completion |
| performance | Workload, baseline/diff | Performance report | Real measurement for claims; budgets checked | completion |
| investigation | Symptoms/context | Investigation report | Evidence supports root cause or explicitly inconclusive | requirements/refactoring/planning |
| refactoring | Approved behavior boundary/tests | Change + evidence | Characterization/regression prove unchanged behavior | verification |
| completion | Accepted verification/review | Completion/knowledge updates | Changed docs and glossary reconciled | release |
| release | Accepted completion, deployment context | Readiness, release/rollback plan | Migration/rollback readiness; no implied deploy authorization | retrospective |
| retrospective | Results/incidents | Lessons/actions | Owners and follow-up verification | affected earlier phase |

Common outcomes: PASS, FAIL, BLOCKED, NOT_APPLICABLE.
N/A chỉ hợp lệ cho conditional artifact/check, có lý do và người duyệt; không
được dùng cho mandatory phase acceptance. Missing prerequisite/response → BLOCKED;
invalid structure/failing mandatory test → FAIL. Acceptance không override FAIL.

## 8. Artifact catalog và single source of truth

| Artifact | Format/path proposal | Source of truth |
|---|---|---|
| Project context | `docs/project/overview.md` | Repository facts and context |
| Constraints/standards | `CONSTRAINTS.md`, concise `AGENTS.md` routing | Engineering policy |
| Shared knowledge | `KNOWLEDGE.md`, `GLOSSARY.md` | Learned facts and terminology |
| Project requirements | `docs/project/{BRD,PRD,SRS}.md` | BR/business, PR/product, FR/NFR/software |
| Project architecture | `docs/project/HLD.md`, `docs/architecture/adr/ADR-*.md` | Boundaries and decisions |
| Feature scope | `docs/features/<slug>/01-discovery.md`, `02-prd.md` | Delta only; links baseline |
| Feature architecture | `03-architecture.md` | Affected architecture; links ADR |
| Feature requirements | `04-srs.md` | FR/NFR/UC and criteria, no duplicated BR |
| Feature design | `05-design.md`, `diagrams/*.mmd`, `contracts/*` | LLD, ERD, sequence, interfaces |
| Test design | `06-testcases.md` | TC and test strategy |
| Planning | `07-plan.md` | TASK, dependencies, verification commands |
| Implementation evidence | `implementation.json` and executable tests | Actual code/test/migration paths, results |
| Verification | `08-test-report.md`, `traceability.json` | Requirement-to-task/code/TC/result relations |
| Review | `09-review.md` with specialist sections | Findings, severity, resolution evidence |
| Completion/release | `10-completion.md`, `docs/releases/<scope>/` | Sync record, readiness/deploy/rollback |
| Hotfix/maintenance | `docs/hotfixes/<slug>/` or feature delta scope | Minimal combined spec/report when appropriate |
| State/approval | `.sdlc/state/<scope>.json`, `.sdlc/approvals/<scope>/` | Resume metadata and decision history |

VSAF inspection confirms its actual feature names are `03-adr.md`, `04-epics.md`,
`05-srs.md`, `07-impl-plan.md`, `08-review.md`, `09-ship.md`; completion updates
shared documents instead of a numbered file. The proposed names above deliberately
differ: separate detailed design, planning before BUILD, and explicit verification
report. These are target adaptations, not claims about VSAF output. Existing
project conventions win where documents already exist. Profile is recorded before drafting:

- Lightweight: one change brief with explicit section IDs for problem, delta
  requirements, criteria, design/risks, TC, TASK; separate evidence/review.
- Standard: feature documents above, BRD as business section if no separate need.
- Comprehensive: project baseline plus feature deltas, explicit ADR/contracts as
  required by risk. Conditional artifacts require rationale, not empty files.

Every template defines purpose, metadata (`id`, `status`, `scope`, `dependencies`,
`traceability`), required sections, validation and acceptance criteria.
Use stable BR/PR/FR/NFR/US/UC/ADR/TASK/TC IDs, unique within declared scope, qualify
cross-scope references. Traceability is proportional, but no in-scope requirement
silently disappears from test mapping.

Standards are guidance (29148, 42010, 12207, 25010, 29119, C4, DDD, INVEST,
Given–When–Then, OpenAPI/AsyncAPI), not an unverified compliance claim.

## 9. Human interaction, state và approval integrity

Phase protocol:

1. Read context, active scope/state, prerequisite files and approvals.
2. Resolve material unknowns via native question; record decisions.
3. Load selected engineering skills and execute only current phase.
4. Write actual draft files, then structural validation and semantic review.
5. Present paths, summary, important decisions, assumptions, risks and results.
6. Ask native question: Accept / Reject / Revise / Review / Pause.
7. Record response for exact file hashes and upstream dependency snapshots.
8. Evaluate gate; only PASS permits completion.

Accept: rehash before recording; if changed since presentation, re-present.
Revise: collect feedback, edit, validate, present and re-ask.
Reject: preserve outputs/history, mark rejected, block dependents, ask reconsider/
regenerate/stop. Review: inspect selected artifact then re-ask. Pause/tool failure/
cancel/timeout: preserve state; no acceptance.

State stores scope/workflow/profile/current phase, artifact paths/status/hashes,
dependencies, pending questions, decisions, validation/evidence references and next
candidate phases. Write changes atomically; malformed state blocks resume.
No database, autonomous scheduler, or conversation-only persistence.

Approval is a separate record, never a self-referential hash embedded in its own
approved file. Record timestamp, actual response, exact artifact set, SHA-256,
dependency fingerprints and validation/evidence snapshot. New artifact versions
or changed dependencies invalidate effective acceptance transitively. Preserve
historical records; do not rewrite past approvals to make new bytes appear accepted.
Resume revalidates accepted snapshots and skips only still-valid completed phases.

Validator checks artifact existence/sections/metadata, references, IDs, criteria,
traceability, required evidence and approval freshness. It treats inputs as data,
never executes commands found inside metadata, and contains paths to project root.
Semantic truth and human identity cannot be proven by JSON or prompt instructions.
No claim of tamper-proof approvals or arbitrary runtime write prevention.

## 10. Native integration

See [native-runtime.md](native-runtime.md) for verified official conventions.
Canonical skills live in `.claude/skills`; OpenCode compatibility discovery reads
them without duplicate copies. Claude entry points are thin skills; OpenCode entry
points are thin `.opencode/commands/sdlc-*.md` adapters. Shared workflow definitions
live in `sdlc/`. Prefix upstream engineering IDs only when needed, retaining
substantive contents and documented mechanical changes.

`AGENTS.md` is a concise router; `CLAUDE.md` points to it. No configuration outside
this project is modified. Project-native integration needs no manifest; if a
reusable plugin bundle is subsequently requested, use an official Claude manifest
with contained components rather than inventing an OpenCode skill-pack manifest.

## 11. Implementation plan và test seams

1. **Design gate:** finish inventories, reconcile sources, present these files,
   native Accept/Reject/Revise. Use existing `agent-setup` repository.
2. **Foundation:** integrate additively in the existing repository; pin selected upstream skills,
   preserve licenses and notices; add native adapters and concise routing.
3. **Contracts and validation, TDD seam:** agree tests first for metadata,
   references, duplicate IDs, traceability, evidence, hashes, dependency changes,
   rejected/missing approvals, resume and path safety. Python `unittest`; typed
   Python + development typechecker where available, no production package engine.
4. **Canonical phases and profiles:** implement contracts, governance, templates
   and all atomic definitions; checkpoint actual artifact set.
5. **Composites:** route lifecycle/scenarios through same phases; acceptance stays
   per phase; checkpoint implementation outputs.
6. **Verification:** targeted tests after each validator change; typecheck
   regularly; full suite at end. Validate Agent Skills shape, adapter references,
   native discovery, artifact generation and failure handling.
7. **Smoke scenarios:** greenfield, brownfield feature, hotfix and refactoring;
   Accept/Reject/Revise, gate failure, stale/transitive approval and resume cases.
   Distinguish scripted fixtures from actual interactive agent execution.
8. **Delivery:** verification report including unavailable tests/enforcement limits;
   final acceptance; commit work on current branch; load `code-review`, review
   against original spec and standards, commit fixes separately.

Test failure fixtures demonstrate validators block completion; they do not prove
an LLM can never ignore a prompt. Native interactive smoke tests must not fabricate
user acceptance or use unattended questions as approvals.

## 12. Approval scope

Approve together: this design, upstream capability inventory/mapping, VSAF artifact
inventory, native runtime evidence and implementation plan. Implementation remains
blocked until explicit acceptance of the presented versions.

Publishing transport: user explicitly requested SSH. `origin` now points to
`git@github.com:vhien2605/agent-setup.git`; noninteractive SSH authentication
confirmed account `vhien2605`. GitHub CLI login is not needed for Git-over-SSH.
Do not create unrelated Git history in the parent folder.
