---
id: artifact-naming-session-continuity:implementation-plan
status: IN_REVIEW
scope: artifact-naming-session-continuity
dependencies: [artifact-naming-session-continuity:requirements, artifact-naming-session-continuity:architecture, artifact-naming-session-continuity:epics, artifact-naming-session-continuity:test-design]
traceability: []
---
# Implementation plan and evidence

## Purpose
Thực thi accepted STORY-001..003 thành ba vertical slices do Terra code, parent
review/verify và user quyết định native checkpoint mỗi slice. Inputs đã được duyệt
tại records 07–13 trong `.sdlc/approvals/artifact-naming-session-continuity/`.
Khi author planning chưa task nào thực thi; hiện TASK-001 và TASK-002 đã Accept (records 14, 16); TASK-003 do parent trực tiếp code
(user chỉ đạo thay Terra) và chờ native Accept. Planning acceptance không cấp quyền commit/publish
hoặc tự Accept implementation.

## Vertical slices
Thứ tự naming → context CLI/storage → shared agent protocol. TASK-001 là tracer
bullet mapping/guidance/validation có thể dùng độc lập; TASK-002 cung cấp command
save/read end-to-end; TASK-003 tích hợp commands vào phase/session workflow để
feature không chỉ là helper rời. Shared paths do một implementer sửa tuần tự.

Không tạo thêm layer-only tasks, không thêm fixed latest path, timer hoặc
migration command. Không sửa historical canonical docs của scope đang có.

## Tasks and dependencies
### TASK-001 — New design home với legacy compatibility
- Outcome: STORY-001/EPIC-001; new default 03-design.md, existing canonical 03-adr.md tiếp tục validate; conflict fail rõ, không rewrite approval.
- Requirements and tests: FR-001, NFR-003 (naming/compatibility portion), EC-005; TC-001, naming/guidance portion TC-006 và supporting gate regression TC-007.
- Affected paths: .sdlc-kit/contracts/output-map.json; filename/contract/ADR reference checks trong .sdlc-kit/scripts/validate.py; active naming references trong .sdlc-kit/templates/, workflows/, references/, contracts/ và .claude/skills/sdlc-*/SKILL.md khi có naming liên quan; .sdlc-kit/references/provenance.json; README.md; tests/test_validation.py.
- Dependencies: Accepted requirements/design/interfaces/TC và planning checkpoint; không phụ thuộc implementation task khác.
- Validation command: Focused `python3 -m unittest discover -s tests -p test_validation.py -q`; `npm test`; `/tmp/opencode/sdlc-typecheck-d8ypegrw/bin/mypy`; `python3 .sdlc-kit/scripts/validate.py --framework`.
- Definition of done: Behavioral RED cho new canonical name, minimal GREEN rồi legacy/conflict/traceability và source-file contract regression có oracle độc lập; existing regression/typecheck/framework PASS; Markdown placeholder controls không bị giảm, diff không chạm user history hoặc agent/provider definitions; parent review và native slice Accept.
- Status: ACCEPTED at native implementation checkpoint record 14; preserved prior evidence remains historical.

### TASK-002 — Timestamp snapshot CLI end-to-end
- Outcome: STORY-002/EPIC-001; save/read qua CLI và Python seam, newest-only, schema/path limits, collision/interruption và stale reporting đúng accepted contract.
- Requirements and tests: FR-002, FR-003; NFR-001, NFR-002 và NFR-003 distribution/CLI portions; EC-001..004; TC-002..005, CLI/package portions TC-006.
- Affected paths: New .sdlc-kit/scripts/context.py; .sdlc-kit/bin/sdlc-kit.mjs; package.json allowlist (không version/publish change); tests/test_context.py; tests/test_installation.py khi cần installed-command assertions; README.md CLI usage.
- Dependencies: TASK-001 native PASS/Accept; accepted public seams trong design và TC; môi trường Linux hardlink/fsync/process-control và authorized temporary mypy venv.
- Validation command: `python3 -m unittest discover -s tests -p test_context.py -q`; `python3 -m unittest discover -s tests -p test_installation.py -q`; `npm test`; mypy command tại TASK-001; `python3 .sdlc-kit/scripts/validate.py --framework`; `npm pack --dry-run --json`.
- Definition of done: Từng behavioral test có RED đúng missing behavior trước minimal GREEN, không viết nguyên batch test rồi claim một RED; TC-002..005 variants được thực thi; process termination test phân biệt simulation; packaging chứa runtime nhưng không project metadata; parent independently verify và user native Accept.
- Status: COMPLETE và parent-verified; native Accept được ghi ở `.sdlc/approvals/artifact-naming-session-continuity/16-implementation-task002.json` và state (nguồn chính thức, không sửa plan sau Accept). Parent evidence ở `.sdlc/evidence/artifact-naming-session-continuity/task-002/parent-*.log`: test_context 23, test_installation 13, `npm test` 107, mypy, framework và `npm pack --dry-run` đều PASS. Limitation: chỉ 4 slice đầu và `--help` có RED→GREEN thật; các test còn lại của Terra và 7 test parent bổ sung (TC-003/TC-004) được thêm sau code, chỉ kiểm bằng mutation (đảo newest, bỏ COLLISION làm test đỏ), không phải RED thật.

### TASK-003 — Agent check-in/checkpoint dùng context CLI
- Outcome: STORY-003/EPIC-001; shared protocol bắt buộc đọc newest trước start/continue và save sau actual safe boundaries/state write, không override canonical gate.
- Requirements and tests: FR-004, NFR-002, NFR-003; TC-005 authority/guidance và TC-006 integration/manual review portions.
- Affected paths: .sdlc-kit/workflows/README.md; .claude/skills/sdlc-governance/SKILL.md; relevant .sdlc-kit/references/context.md, governance-state.md và contracts/runtime-state.md; templates/feature-plan.md nếu cần navigation guidance; .sdlc-kit/references/provenance.json; README.md; tests/test_context.py hoặc tests/test_validation.py cho protocol controls.
- Dependencies: TASK-002 native PASS/Accept với CLI/module contract đã verify; TASK-001 naming đã accepted; không sửa definition trong .opencode/agents hoặc provider configuration.
- Validation command: Focused tests cho affected existing seams; `npm test`; mypy và framework commands TASK-001; `npm pack --dry-run --json`; parent manual review đối chiếu TC-005/TC-006.
- Definition of done: RED/GREEN cho guard có thể automate, actual parent review cho prose; missing context dùng bounded canonical discovery, invalid/stale chặn dependent actions, no history body fallback; CURRENT không là Accept hoặc proof full-tree/test completion; real session assurance chưa chạy được ghi limitation; native slice Accept.
- Status: COMPLETE và parent-verified; native Accept (nếu có) nằm ở approval record 17 và state, không sửa plan sau Accept. Parent coded trực tiếp theo chỉ đạo của user (không qua Terra). Guidance gồm context read newest-only khi start/resume, context save tại safe boundary, STALE/invalid/missing chặn hành động phụ thuộc, bounded canonical discovery khi thiếu context, và 'never approval'. Limitations: (1) guidance là văn bản, không có enforcement toàn runtime; (2) chưa chạy phiên agent thật nên không chứng minh agent tuân thủ end-to-end; (3) test guidance là kiểm tra chuỗi cố định, chỉ bắt hồi quy nội dung chứ không chứng minh hành vi agent; (4) test authority CURRENT≠Accept PASS ngay khi viết vì validator đã chặn sẵn, đóng vai regression control chứ không phải RED.

## Checkpoint review
| Checkpoint | Tasks covered | Status | Human decision |
|---|---|---|---|
| Naming slice gate | TASK-001 | PASS at recorded checkpoint | Accept: `.sdlc/approvals/artifact-naming-session-continuity/14-implementation-task001.json` |
| Context CLI slice gate | TASK-002 | PASS | Accept: `.sdlc/approvals/artifact-naming-session-continuity/16-implementation-task002.json` |
| Protocol/integration slice gate | TASK-003 | PASS at parent verification | Chờ native Accept (record 17 nếu được Accept) |
| Final independent verification | TASK-001..003 | Not reached | Chưa nghiệm thu feature |

Mỗi producing phase/slice vẫn có gate riêng; tổng hợp ba tasks không gộp approval.
Parent chỉ giao task tiếp theo cho Terra khi task trước fresh PASS/Accept.

## Validation and rollout
| Scope | Command | Environment | Failure action |
|---|---|---|---|
| Naming/public validator | Focused test_validation unittest và framework validator ở TASK-001 | Python với existing PyYAML | Nếu FAIL, giữ RED/evidence và sửa đúng slice, không giảm assertions |
| Context/storage/CLI | Focused test_context và test_installation commands TASK-002 | Linux, Node/Python hiện tại, isolated fixture dirs | Missing hardlink/process control là BLOCKED, không đổi thành simulated PASS |
| Full regression | `npm test` | Existing project dependencies; package-local fixture installs của suite | Nonzero chặn slice completion |
| Strict Python typing | `/tmp/opencode/sdlc-typecheck-d8ypegrw/bin/mypy` | User-authorized isolated mypy/types-PyYAML venv, pyproject.toml | Missing tool là BLOCKED; không auto install môi trường khác |
| Package exclusion | `npm pack --dry-run --json` | Local npm, không publish | Missing runtime hoặc ship context/state/approval/evidence là FAIL |
| Authority/privacy/prose | Parent inspect actual diff và TC-005/TC-006 | No real credentials, scope-local fixture | Mandatory finding chặn nghiệm thu; không suy ra agent E2E từ static test |

No database/data migration/public deployment. Existing installer no-overwrite
giữ nguyên: thay package không tự migrate kit đã cài. Code recovery giữ user work
nguyên vẹn; chỉ đề xuất scoped revert do user authorize, không reset/cleanup tự động.
Không commit/push/publish/version bump trong plan này.

## Slice and changed paths
TASK-002 actual paths: `.sdlc-kit/scripts/context.py` (new), `.sdlc-kit/bin/sdlc-kit.mjs`
(`context` dispatch), `package.json` (allowlist), `tests/test_context.py` (23 tests),
`README.md` (CLI usage), `tests/test_installation.py` (help và installed-command assertions),
`--help` của `sdlc-kit.mjs` nhắc `context`. No TASK-003 protocol wiring.

TASK-003 actual paths: `.sdlc-kit/workflows/README.md` (Start/resume context read, mục Session continuity, mục Question budget), `.claude/skills/sdlc-governance/SKILL.md`, `.sdlc-kit/references/governance-state.md` (Resume), `.sdlc-kit/contracts/runtime-state.md`, `.sdlc-kit/references/provenance.json` (wrapper hash của skill), `AGENTS.md` (con trỏ question budget), `README.md`, `tests/test_context.py` (ProtocolTests). Không sửa `.sdlc-kit/references/context.md` (upstream snapshot), `templates/feature-plan.md`, `.opencode/agents` hay provider config.

TASK-001 actual tracked paths: `.sdlc-kit/contracts/output-map.json`,
`.sdlc-kit/contracts/content-quality.md`, `.sdlc-kit/scripts/validate.py`,
`.sdlc-kit/references/governance-state.md`, `.sdlc-kit/references/interfaces.md`,
`.sdlc-kit/references/provenance.json`, `.sdlc-kit/templates/README.md`,
`.sdlc-kit/templates/feature-architecture.md`,
`.sdlc-kit/templates/feature-requirements.md`,
`.sdlc-kit/workflows/commands/plan.md`,
`.sdlc-kit/workflows/phases/architecture.md`, `design.md`, `domain.md`,
`interfaces.md`, `investigation.md`, `refactoring.md`, `requirements.md`,
`.claude/skills/sdlc-core-interface-design/SKILL.md`, `README.md`, và
`tests/test_validation.py`. Execution updates ở file plan này; logs/manifests
ở `.sdlc/evidence/artifact-naming-session-continuity/task-001/`. No TASK-002/003
runtime hoặc protocol wiring.

Các path ở TASK là **planned**, không được gọi là actual changed paths. Terra
ghi actual diff từng slice sau khi triển khai. Bảo toàn untracked `.sdlc/smoke/`,
`docs/framework-design/haiku-run/`, existing approvals và unrelated files.
Output checkpoint phải include code/tests/runtime source có đổi dưới `file` hoặc
applicable structured contracts, không chỉ include plan. Root kit được reuse,
không install/copy mỗi phase.

## Red and green evidence
Actual TASK-001 execution, UTC; fingerprint column points to JSON manifest with
command, timestamp, exit và SHA-256 source/test bytes at that run. RED logs remain
historical failures, không là mandatory passing evidence.

| TASK | Stage | Command | Timestamp | Exit | Log | Fingerprint |
|---|---|---|---|---|---|---|
| TASK-001 | RED naming | `python3 -m unittest discover -s tests -p test_validation.py -k test_new_feature_default_design_home -v` | 2026-12-20T16:17:58.045791+00:00 | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/01-naming-red.log` | `01-naming-red.json` in same folder |
| TASK-001 | GREEN naming | same focused naming command | 2026-12-20T16:18:13.188247+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/02-naming-green.log` | `02-naming-green.json` in same folder |
| TASK-001 | RED source | `python3 -m unittest discover -s tests -p test_validation.py -k test_source_file_contract_accepts_validator_literal_and_rejects_empty -v` | 2026-12-20T16:18:30.218974+00:00 | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/03-source-red.log` | `03-source-red.json` in same folder |
| TASK-001 | GREEN source | same focused source command | 2026-12-20T16:18:40.537578+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/04-source-green.log` | `04-source-green.json` in same folder |
| TASK-001 | RED conflict | `python3 -m unittest discover -s tests -p test_validation.py -k test_feature_aggregate_conflict_is_rejected_without_mutation -v` | 2026-12-20T16:18:55.170886+00:00 | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/05-conflict-red.log` | `05-conflict-red.json` in same folder |
| TASK-001 | GREEN conflict | same focused conflict command | 2026-12-20T16:19:12.452194+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/06-conflict-green.log` | `06-conflict-green.json` in same folder |
| TASK-001 | RED ADR | `python3 -m unittest discover -s tests -p test_validation.py -k test_new_design_home_owns_adr_references -v` | 2026-12-20T16:19:25.520741+00:00 | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/07-adr-red.log` | `07-adr-red.json` in same folder |
| TASK-001 | GREEN ADR | same focused ADR command | 2026-12-20T16:19:38.778529+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/08-adr-green.log` | `08-adr-green.json` in same folder |
| TASK-001 | RED contract | `python3 -m unittest discover -s tests -p test_validation.py -k test_new_design_home_rejects_wrong_document_contract -v` | 2026-12-20T16:19:49.806283+00:00 | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/09-contract-red.log` | `09-contract-red.json` in same folder |
| TASK-001 | GREEN contract | same focused contract command | 2026-12-20T16:20:04.161337+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/10-contract-green.log` | `10-contract-green.json` in same folder |
| TASK-001 | focused | `python3 -m unittest discover -s tests -p test_validation.py -q` | 2026-12-20T16:22:22.961420+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/11-focused.log` | `11-focused.json` in same folder |
| TASK-001 | regression | `npm test` | 2026-12-20T16:22:23.286038+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/12-full.log` | `12-full.json` in same folder |
| TASK-001 | typecheck | `/tmp/opencode/sdlc-typecheck-d8ypegrw/bin/mypy` | 2026-12-20T16:22:29.033218+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/13-mypy.log` | `13-mypy.json` in same folder |
| TASK-001 | framework | `python3 .sdlc-kit/scripts/validate.py --framework` | 2026-12-20T16:22:29.208907+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/14-framework.log` | `14-framework.json` in same folder |
| TASK-001 | RED custom homes | `python3 -m unittest discover -s tests -p test_validation.py -k test_recorded_custom_home_conflict_and_symlink_are_rejected -v` | 2026-12-20T16:26:18.585840+00:00 | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/23-custom-red.log` | `23-custom-red.json` in same folder |
| TASK-001 | GREEN custom homes | same focused custom homes command | 2026-12-20T16:26:39.425103+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/24-custom-green.log` | `24-custom-green.json` in same folder |
| TASK-001 | RED packaging order | `python3 -m unittest discover -s tests -p test_validation.py -k test_governance_packaging_order_matches_output_map -v` | 2026-12-20T16:26:53.541140+00:00 | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/25-order-red.log` | `25-order-red.json` in same folder |
| TASK-001 | GREEN packaging order | same focused packaging order command | 2026-12-20T16:27:15.293274+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-001/26-order-green.log` | `26-order-green.json` in same folder |
| TASK-002 | RED CLI save | `python3 -m unittest discover -s tests -p test_context.py -k test_save_valid_summary_returns_saved -v` | 2026-12-20T16:33:27.490075+00:00 | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-002/01-cli-red.log` | `01-cli-red.json` in same folder |
| TASK-002 | GREEN minimal CLI save | same focused CLI save command | 2026-12-20T16:35:37.464046+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-002/02-cli-green.log` | `02-cli-green.json` in same folder |
| TASK-002 | RED CLI read | `python3 -m unittest discover -s tests -p test_context.py -k test_read_returns_saved_snapshot -v` | 2026-12-20T16:35:56.921041+00:00 | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-002/03-read-red.log` | `03-read-red.json` in same folder |
| TASK-002 | GREEN minimal CLI read | same focused CLI read command | 2026-12-20T16:36:26.563040+00:00 | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-002/04-read-green.log` | `04-read-green.json` in same folder |
| TASK-002 | RED help | `python3 -m unittest discover -s tests -p test_installation.py -k test_help_lists_context_command -v` | see json | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-002/17-help-red.log` | `17-help-red.json` in same folder |
| TASK-002 | GREEN help | same focused help command | see json | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-002/18-help-green.log` | `18-help-green.json` in same folder |
| TASK-003 | RED protocol | `python3 -m unittest discover -s tests -p test_context.py -k ProtocolTests -v` | log mtime | 1 | `.sdlc/evidence/artifact-naming-session-continuity/task-003/01-protocol-red.log` | log only; guidance và runtime-state assertions fail vì thiếu nội dung |
| TASK-003 | GREEN protocol | same focused command | log mtime | 0 | `.sdlc/evidence/artifact-naming-session-continuity/task-003/02-protocol-green.log` | log only; test file sau đó thêm question-budget test |

Legacy retention và symlink rejection đã có thêm behavioral controls; Markdown,
JSON và YAML placeholder negative controls vẫn tồn tại. Intended later RED:
- TASK-002: public context module/CLI behavior absent; import/usage-only lỗi cần
  phân biệt setup failure với behavioral RED; test contract phải chạy được và fail
  vì missing feature trước khi gọi RED hợp lệ.
- TASK-003: guidance/protocol check fail vì chưa bắt buộc context check-in; prose
  review phải ghi observation thật, không dùng test chuỗi làm proof runtime compliance.

Log actual commands, UTC, exit và source/test fingerprints trong project-local
`.sdlc/evidence/artifact-naming-session-continuity/`; sau execution thêm bảng
TASK/Stage/Command/Timestamp/Exit/Log/Fingerprint theo implementation contract.
Không hash plan vào chính nội dung của nó: manifest source/test fingerprints là
separate evidence, còn full current artifact hashes ở state. Preserve RED logs
nonzero như history, không đánh dấu mandatory GREEN result. Sau ghi evidence rows,
rerun final focused/full/typecheck/framework trên stable snapshot rồi record state.

## Design deviations and migrations
Hiện không có approved deviation. Nếu code/test tìm contract mâu thuẫn hoặc cần
seam mới, dừng task và reopen owning phase trước khi đổi production behavior.
Không normalize/update historical approval hashes để hợp naming mới.
Refactoring là activity riêng sau minimal GREEN và regression rerun, không
smuggle broad cleanup vào ba tasks này.

Supporting baseline defect đã reproduce: generic file contract áp dụng heuristic
placeholder lên source validator chứa chính literal regex đó, làm actual changed
source không thể checkpoint. TC-007 revision đã được native Accept tại record 12
và planning tại record 13 trước code; implementation acceptance vẫn chưa có.
TASK-001 chỉ tách check này cho plain source text; giữ empty-file/contained-path
checks và mọi Markdown/structured-document content controls. Không né bằng cách
bỏ source khỏi output set hoặc sửa literal/fixtures cho dễ PASS.

## Acceptance criteria
- TASK-001 → TASK-002 → TASK-003 là acyclic và mỗi slice có user-visible outcome,
  FR/NFR/TC links, file owner, validation và done criterion.
- Planning acceptance không phải implementation acceptance; TASK-001 có execution
  evidence thực tế ở trên, TASK-002/003 và evidence chưa thực thi vẫn NOT_RUN.
- Không scope creep sang timer, migration, agent/provider config, user-history cleanup.
- Native planning Accept cho đúng bytes/dependencies trước khi Terra viết tests/code.
