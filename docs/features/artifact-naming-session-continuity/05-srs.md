---
id: artifact-naming-session-continuity:requirements
status: IN_REVIEW
scope: artifact-naming-session-continuity
dependencies: [artifact-naming-session-continuity:product, artifact-naming-session-continuity:architecture, artifact-naming-session-continuity:epics]
traceability: []
---
# Software requirements — naming và session continuity

## 0. Document control
| Field | Value |
|---|---|
| Scope/version/owner | artifact-naming-session-continuity; SRS draft 2; Terra drafts, parent resolves review, user accepts |
| Baseline and inputs | Accepted `02-prd.md`, `03-adr.md`, `04-epics.md`; `docs/project/overview.md`, `CONSTRAINTS.md`, và transitive `01-discovery.md`; approvals trong `.sdlc/state/artifact-naming-session-continuity.json` |
| Change/decision history | Revision 2 derives concrete bounds/selection/errors từ architecture revision; architecture revision và SRS đều cần fresh native acceptance, không tự grandfather HLD approval |
| Applicability | Standard feature; local CLI và filesystem; không có HTTP, database hoặc event bus theo architecture; parent review applicability |

Đây là draft requirements, không phải implementation hay approval. Approval và
evidence có authority riêng trong canonical state, không nằm trong snapshot.

## 1. Introduction
### Purpose
Định nghĩa hành vi quan sát được cho naming tương thích và continuity theo
checkpoint đã lưu; không tái tạo system-wide SRS. `02-prd.md` sở hữu PR/US,
`03-adr.md` sở hữu ADR và `04-epics.md` sở hữu STORY.

## 2. Business and system context
CLI hiện có chỉ setup/init/help; output map hiện dùng `03-adr.md`, còn protocol
resume hiện có kiểm tra state/approval nhưng chưa chứng minh timestamp snapshot.
Hành vi mới bên dưới là mục tiêu, không phải kết quả đã triển khai.

| Actor | Goal | Permission | Source |
|---|---|---|---|
| Developer/maintainer | Tạo scope mới hoặc tiếp tục canonical home cũ | Được chọn scope; không tự migrate hay sửa acceptance history | PR-001, US-001 |
| Agent | Lưu progress, đọc newest và xác định bước kế tiếp | Được gọi local context CLI; snapshot không cấp quyền hành động | PR-002, US-002, PR-003, US-003 |
| User/parent | Quyết định acceptance và điều phối | User quyết định tại native checkpoint; parent review/verify, không tự Accept | BR-003; `CONSTRAINTS.md` |

## 3. System overview
Theo ADR-001, routing mặc định mới dùng `03-design.md`, nhưng canonical home
đã ghi của scope cũ được giữ. Theo ADR-002 và ADR-003, agent chỉ định project
và active scope, gọi `sdlc-kit context save/read`; save nhận JSON qua stdin,
read trả JSON; lỗi dùng stderr và nonzero. Context module là boundary lưu và
chọn snapshot; validator canonical vẫn riêng và read-only. Agent dùng summary
để điều hướng, không thực thi command trong summary, rồi kiểm tra repo và
approval/dependency cần thiết trước hành động.

## 4. Provisional data model
| Entity | Field | Type | Validation | Sensitivity |
|---|---|---|---|---|
| Snapshot | scope | Scope identifier bắt buộc | Phải khớp active scope và nằm trong project; từ chối escape/symlink không an toàn | Metadata nội bộ project |
| Snapshot | phase/task và progress | Summary JSON theo schema trong ADR-002/ADR-003 | phase bằng canonical state.phase; task nonblank string hoặc null; completed/in_progress/blockers arrays tối đa 32 items | Không chứa transcript đầy đủ |
| Snapshot | decision rationale và source pointers | Summary và references | Chỉ chứa lý do liên quan; pointer không phải lệnh và không là approval | Không chứa credentials/token |
| Snapshot | verification status/evidence pointers | Status và references | Phân biệt đã chạy với chưa chạy; không sao chép log làm authority | Nội bộ project, tránh secrets |
| Snapshot | blockers và next action | Summary | Nêu blocker và bước đề xuất; không là quyền thực thi | Nội bộ project |
| Snapshot | repo/canonical-state fingerprints | repo.head và map relative path → SHA-256 | Union state file, state.artifacts, state.source_files và explicit source_files; tối đa 128 unique files; không .sdlc/context paths | Metadata nội bộ project |
| Snapshot file | UTC timestamp | YYYYMMDDTHHMMSSffffffZ trong filename và saved_at | Valid calendar UTC; saved_at bằng filename stem; collision không overwrite; không dùng mtime | Metadata nội bộ project |

Mỗi file là một checkpoint đã publish trực tiếp dưới `.sdlc/context/<scope>/`;
không phải bảng database. Snapshot không sở hữu hay thay thế state, spec, approval
hoặc evidence. Không có fixed file/folder `latest`; retention và cleanup không
được tự thực hiện trong scope này.

## 5. Functional requirements
### FR-001 — Route design home mới và giữ legacy identity
- Source: PR-001, US-001, BR-001, BR-003; STORY-001; ADR-001.
- Actor: Developer/maintainer và agent làm việc trong project.
- Preconditions: Project và scope được xác định; scope cũ có canonical path đã ghi hoặc scope mới cần output home.
- Inputs: Scope và canonical artifact record nếu đã tồn tại; output map/guidance cho scope mới.
- Main flow: Với scope mới, route aggregate đến `03-design.md` với ADR là record bên trong. Với scope cũ có canonical `03-adr.md` hợp lệ đã ghi, giữ path, artifact ID và contract `feature-architecture`; validator kiểm tra theo canonical record hiện hữu.
- Postconditions: Scope có một canonical aggregate home; acceptance history không bị rewrite hoặc tự migrate.
- Error cases: Nếu cùng canonical feature directory có cả 03-adr.md và 03-design.md là regular files, validator báo conflict; unsafe symlink bị từ chối, không dùng để né conflict; không chọn, rename hoặc overwrite âm thầm.
- Acceptance criteria: Given một scope mới chưa có aggregate, when chọn default home, then kết quả là `03-design.md`. Given scope cũ có canonical `03-adr.md` hợp lệ, when validate/resume, then giữ nguyên path và approval bytes. Given hai homes conflict, when resolve, then báo lỗi và không sửa cả hai.

### FR-002 — Save snapshot timestamped tại safe boundary
- Source: PR-002, US-002, BR-002; STORY-002, STORY-003; ADR-002, ADR-003.
- Actor: Agent được phép làm việc trong project.
- Preconditions: Active scope rõ ràng; agent có summary hợp lệ và chủ động gọi save tại safe boundary.
- Inputs: Explicit project/scope và UTF-8 JSON stdin tối đa 32768 bytes theo schema summary của ADR-002/ADR-003; scope lowercase ASCII slug dài 1–64 ký tự; timestamp UTC microseconds do writer tạo; canonical state tối đa 131072 bytes phải tồn tại, schema_version exact integer 1, matching scope/phase.
- Main flow: Validate scope, containment và payload (reject duplicate/unknown keys, wrong types, string quá 2048 characters, arrays quá 32 items trừ source_files tối đa 64); capture fingerprints theo chương 4 và Git HEAD hoặc null; serialize snapshot tối đa 131072 bytes; fsync complete unique temp sibling rồi exclusive atomic publication theo ADR-003. Không dùng fixed latest file/folder hoặc timer nền.
- Postconditions: Save thành công tạo một checkpoint có thể chọn theo timestamp; các checkpoint đã tồn tại không bị overwrite. Snapshot chỉ chứa progress đã lưu, không là approval.
- Error cases: Input/state missing, malformed, oversized hoặc unsafe pointer bị từ chối trước publish; lỗi I/O/unsupported atomic operation/collision báo lỗi theo bảng interfaces. Cùng timestamp chỉ một writer thắng, writer khác lỗi không overwrite; temporary file không phải checkpoint. Unlink temp lỗi sau publish không xóa final hoặc tự retry giả định chưa lưu.
- Acceptance criteria: Given summary hợp lệ, when gọi save, then có một snapshot timestamped chứa phase/task, progress, rationale, verification, blockers, next action và fingerprints; không có fixed latest. Given collision hoặc lỗi trước publish, when save thất bại, then checkpoint đã tồn tại giữ nguyên bytes và không có checkpoint chưa hoàn chỉnh được coi là published.

### FR-003 — Chọn và đọc một newest snapshot
- Source: PR-002, US-002, BR-002; STORY-002; ADR-002, ADR-003.
- Actor: Agent đang bắt đầu hoặc tiếp tục active scope.
- Preconditions: Explicit project và active scope hợp lệ; read chỉ xem metadata tên file trong folder scope đó.
- Inputs: Chỉ filenames YYYYMMDDTHHMMSSffffffZ.json có calendar UTC hợp lệ trong active scope; snapshot body tối đa 131072 bytes của timestamp lớn nhất; schema version 1 theo ADR-003.
- Main flow: Enumerate tên file active scope, bỏ qua temp và tên không đúng grammar/calendar, chọn timestamp UTC lớn nhất không theo mtime rồi chỉ mở một body; validate full schema, scope, saved_at bằng filename stem, required own-state fingerprint và so stored fingerprints/Git HEAD. CURRENT trả snapshot JSON; STALE trả changed_paths không kèm summary, không refresh hashes.
- Postconditions: Không đọc body history hoặc scope khác để chọn snapshot; pointer chỉ được mở sau đó khi cần cho bước hiện tại hoặc revalidation.
- Error cases: Không có filename hợp lệ là MISSING; newest body malformed, duplicate keys, wrong schema/scope/timestamp, empty/missing own-state fingerprint là INVALID_INPUT; unsafe pointers/path là UNSAFE_PATH. Không âm thầm fallback sang body cũ. I/O lỗi được phân biệt; stale được báo riêng, không trình bày như current. Missing tracked file là changed_paths; symlink thay thế bị từ chối trước khi follow.
- Acceptance criteria: Given hai snapshot hợp lệ có timestamp khác nhau và mtime đảo ngược, when read, then body timestamp lớn nhất được trả và body cũ không được mở. Given newest malformed và bản cũ hợp lệ, when read, then báo lỗi, không đọc body cũ để fallback. Given scope khác, when read active scope, then không enumerate hoặc mở nội dung scope khác.

### FR-004 — Check-in và revalidate trước khi tiếp tục
- Source: PR-003, US-003, BR-003; STORY-003; ADR-002, ADR-003.
- Actor: Agent bắt đầu/tiếp tục scope; user giữ quyền native acceptance.
- Preconditions: Scope đã được xác định; action dự kiến có dependencies và authority áp dụng.
- Inputs: Kết quả FR-003, repo hiện tại, canonical state và các artifact/approval/evidence liên quan đến bước hiện tại.
- Main flow: Shared protocol yêu cầu agent check newest khi start/resume; dùng summary làm navigation, đối chiếu repo và rehash/revalidate canonical state, transitive dependencies, approvals và evidence cần thiết trước action. Save progress tại safe boundaries, không chờ riêng lúc kết thúc session.
- Postconditions: Chỉ bước có prerequisite và authority hiện hành mới được đề xuất thực hiện; summary hoặc read thành công không cấp approval, không xác nhận test đã chạy, không tự thực thi next action.
- Error cases: Missing context yêu cầu fresh-start/canonical discovery có giới hạn; invalid hoặc stale được báo rõ và chặn hành động phụ thuộc cho tới khi xử lý và revalidate. Missing/stale approval hoặc evidence chặn phase tương ứng; không tạo Accept hay refresh approval history.
- Acceptance criteria: Given snapshot nói phase đã được Accept nhưng canonical approval thiếu hoặc hash stale, when agent check-in, then báo blocker và không tiến phase đó. Given context thiếu, when start, then báo thiếu và dùng canonical discovery cần thiết, không suy ra completed work. Given crash trước publish, when resume, then không khẳng định work chưa được lưu là đã hoàn tất.

### Use cases and acceptance scenarios
**UC-001 — Design home:** Developer tạo scope mới hoặc resume scope cũ; trigger
là chọn output home. Theo FR-001, route tên mới hoặc giữ path cũ; conflict dừng
để xử lý thay vì tự chọn.

**UC-002 — Checkpoint và read:** Agent với scope hợp lệ gọi save tại safe boundary
rồi agent khác gọi read cùng scope. Theo FR-002/FR-003, checkpoint được publish,
read chọn một body newest; invalid newest hoặc lỗi publish trả failure thay vì
giả thành công. Không bắt đầu timer.

**UC-003 — Safe resume:** Agent khởi đầu hoặc tiếp tục scope; trigger là start/
resume. Theo FR-003/FR-004 và NFR-002, đọc newest, kiểm tra các canonical
dependencies cần thiết rồi xác định frontier. Missing/invalid/stale hoặc approval
không còn hiệu lực chặn hành động phụ thuộc; không chạy command từ snapshot.

### Edge cases
#### EC-001 — Collision hoặc concurrent save
- Condition: Hai save cùng tạo timestamp/đích checkpoint hoặc tranh quyền publish.
- Expected behavior: MUST NOT overwrite checkpoint đã tồn tại; save không publish được MUST báo failure, không báo thành công giả.
- Requirements: FR-002, NFR-001.

#### EC-002 — Crash giữa prepare và publish
- Condition: Process dừng sau khi tạo temporary sibling nhưng trước khi publish checkpoint hoàn chỉnh.
- Expected behavior: Temporary file MUST NOT được chọn là checkpoint; MUST NOT khẳng định progress chưa publish đã được lưu.
- Requirements: FR-002, FR-003, FR-004, NFR-001.

#### EC-003 — Newest bị hỏng hoặc không đầy đủ
- Condition: File published có timestamp mới nhất nhưng body malformed, thiếu dữ liệu bắt buộc hoặc không khớp scope.
- Expected behavior: Read MUST báo invalid và MUST NOT fallback âm thầm hoặc mở body cũ để recovery.
- Requirements: FR-003, FR-004, NFR-002.

#### EC-004 — Drift hoặc authority không còn hợp lệ
- Condition: Repo/fingerprint liên quan thay đổi, hoặc canonical approval/dependency/evidence thiếu, stale hay không được Accept.
- Expected behavior: MUST báo stale hoặc blocker tương ứng và MUST NOT cho phép summary thay thế revalidation hoặc tạo approval.
- Requirements: FR-003, FR-004, NFR-002.

#### EC-005 — Hai aggregate homes conflict
- Condition: `03-adr.md` và `03-design.md` cùng tạo conflict về canonical home của một scope.
- Expected behavior: Resolution MUST dừng và báo conflict; MUST NOT tự chọn, rename hoặc ghi đè một home.
- Requirements: FR-001, NFR-003.

## 6. State and behavioral models
| State | Event | Condition | Next state | Observable result |
|---|---|---|---|---|
| Chưa publish | Save hợp lệ | Publish atomic thành công | Checkpoint đã publish | Save success; checkpoint mới chọn được |
| Chưa publish | Save lỗi/crash | Collision hoặc publish chưa hoàn tất | Không có checkpoint mới hoàn chỉnh | Failure nếu process còn chạy; temp không là checkpoint |
| Có checkpoints | Read | Newest hợp lệ và fingerprints phù hợp | Summary để navigation | Một body newest, JSON và freshness outcome |
| Có checkpoints | Read | Newest invalid hoặc không thể xác định an toàn | Blocked | Báo lỗi, không fallback history |
| Summary đã đọc | Check-in | Repo hoặc canonical dependencies/approvals stale | Blocked | Báo drift/blocker; không cấp quyền |
| Summary đã đọc | Check-in | Dependencies và authority cần thiết hợp lệ | Frontier được xác định | Có thể đề xuất bước tiếp theo; không tự thực thi |
| Không có context | Start/resume | Missing snapshot | Fresh-start discovery | Báo missing; chỉ tìm canonical inputs cần thiết |

## 7. Business rules and validation
| Rule | Input or condition | Validation | Failure outcome | Source |
|---|---|---|---|---|
| RULE-001 | Canonical design home | Scope mới dùng `03-design.md`; scope cũ giữ path đã ghi hợp lệ; một home không conflict | Báo conflict, không thay đổi lịch sử | FR-001; ADR-001 |
| RULE-002 | Project/scope/payload khi save/read | Scope rõ, contained; từ chối unsafe symlink/path và payload invalid/oversized | Báo lỗi; không ghi ngoài project | FR-002, FR-003; ADR-003 |
| RULE-003 | Published snapshot selection | Timestamp UTC hợp lệ lớn nhất theo filename grammar; temp/nonconforming names không là snapshot; không dùng mtime | Missing/invalid báo rõ; không silent fallback | FR-003; ADR-003 |
| RULE-004 | Summary so với canonical authority | Kiểm tra fingerprints và approvals/dependencies/evidence liên quan; summary không thực thi | Drift hoặc thiếu authority chặn action phụ thuộc | FR-004; BR-003 |

## 8. Quality requirements
### NFR-001 — Checkpoint integrity
- Source: PR-002, US-002; STORY-002; ADR-003; `CONSTRAINTS.md` crash honesty.
- Attribute: Reliability và filesystem safety.
- Environment: Local project filesystem, timestamped snapshots của một active scope; có thể xảy ra collision hoặc process chết khi save.
- Metric: Số checkpoint đã tồn tại bị overwrite và số temporary/incomplete file được xem là published.
- Threshold: Cả hai bằng 0 trong các trường hợp collision, concurrent publish và interrupted write được kiểm thử; không hứa power-loss durability vượt filesystem semantics.
- Assessment: Test-design owner xác định fault injection và independent byte/read oracle; chưa chạy test.

### NFR-002 — Bounded reads và authority safety
- Source: PR-002, US-002, PR-003, US-003; STORY-002, STORY-003; `CONSTRAINTS.md` latest-only và authority.
- Attribute: Privacy, reliability và security.
- Environment: Một active scope có nhiều snapshot và project có scope khác; có thể có malformed newest hoặc stale canonical state.
- Metric: Số snapshot bodies được mở trong selection/read mặc định và số scope khác được enumerate hoặc đọc.
- Threshold: Tối đa một body của active scope, bằng 0 body history và 0 scope khác; thiếu/invalid/stale không tạo Accept hoặc completion. Related canonical pointers chỉ được mở khi cần cho bước hiện tại hoặc revalidation.
- Assessment: Test-design owner quan sát read boundary và negative approval/drift cases; chưa chạy test. Không đặt latency SLA.

### NFR-003 — Compatibility và phân phối
- Source: PR-001, US-001; STORY-001; ADR-001, ADR-002; `CONSTRAINTS.md` compatibility và packaging.
- Attribute: Compatibility và privacy.
- Environment: New scope, legacy scope có canonical path, Node >=18, Python 3.10+; package và project-local install.
- Metric: Canonical legacy path/approval bytes bị sửa tự động; context/state/approval/evidence project bị đưa vào package; setup/init bị thay đổi.
- Threshold: Không tự sửa legacy path/approval, không ship project metadata nêu trên, giữ behavior setup/init không overwrite; không thêm dependency hoặc auto-install/publish.
- Assessment: Test-design owner xác định legacy/new/conflict fixtures và package/CLI checks; verification owner kiểm tra package thực tế sau implementation; chưa chạy.

## 9. Constraints and interfaces
Không có migration command, bulk rename, background timer/daemon/hook,
transcript recovery, tự Accept, commit, push, install hoặc publish. Existing
installed kit không được tuyên bố tự upgrade. CLI local không cần HTTP/OpenAPI,
database hay event bus theo HLD; parent review applicability. Snapshot không chứa
credentials/token/full chat; không gửi snapshot qua network. Agent compliance là
giới hạn của guidance, không phải runtime-wide enforcement.

### Detailed design and interfaces
| Operation | Input | Success | Errors | Authorization | Owner |
|---|---|---|---|---|---|
| Output routing/validation | Scope và canonical artifact record | FR-001 home hợp lệ | Conflict/invalid record dừng, không rewrite | Local project workflow; human xử lý conflict | ADR-001; output map/validator |
| `sdlc-kit context save <scope> [--project <dir>]` | Bounded UTF-8 JSON stdin; default project current directory | JSON stdout status SAVED và snapshot_path; exit 0 | JSON stderr status ERROR: USAGE/INVALID_INPUT/MISSING/UNSAFE_PATH exit 2; IO_ERROR/COLLISION/ATOMIC_UNSUPPORTED exit 4 | Local filesystem authority, không cấp approval | ADR-002/ADR-003; context module |
| `sdlc-kit context read <scope> [--project <dir>]` | Explicit scope, existing project; không stdin | JSON stdout status CURRENT, snapshot_path và snapshot; exit 0 | Same JSON stderr errors; STALE exit 3 stdout chỉ status/snapshot_path/changed_paths, không summary | Agent cùng scope; output không cấp approval | ADR-002/ADR-003; context module |
| Canonical gate/check-in | Relevant state, current artifacts, approvals/evidence và repo | Xác định frontier theo authority hiện tại | Missing/stale/invalid chặn phase liên quan | Native user acceptance riêng; agent không tự Accept | `CONSTRAINTS.md`; validator và shared workflow |

Schema/bounds đầy đủ nằm một home trong architecture revision, phần
“Scope, paths và snapshot schema”; SRS yêu cầu behavior/boundaries tương ứng mà
không lặp nguyên schema. Error message không echo secrets/input. changed_paths
sort lexical, Git HEAD đổi biểu diễn bằng @git-head. Python seams được khai báo
ở architecture; TC phải reuse, không thêm test-only seam chưa được duyệt.

## 10. Requirement traceability
| Requirement | Source PR or US | Use case | TC or design frontier | Status |
|---|---|---|---|---|
| FR-001 | PR-001, US-001; STORY-001 | UC-001 | Test-design owner: new/legacy/conflict routing | Future mapping; chưa chạy |
| FR-002 | PR-002, US-002; STORY-002, STORY-003 | UC-002 | ADR-002/ADR-003 schema/publish; test-design owner: bounds/fault/collision | TC mapping sau SRS acceptance; chưa chạy |
| FR-003 | PR-002, US-002; STORY-002 | UC-002, UC-003 | ADR-003 filename/error contract; test-design owner: read boundary | TC mapping sau SRS acceptance; chưa chạy |
| FR-004 | PR-003, US-003; STORY-003 | UC-003 | ADR-003 fingerprint/revalidation; test-design owner: stale/authority | TC mapping sau SRS acceptance; chưa chạy |
| NFR-001 | PR-002, US-002; STORY-002 | UC-002 | Test-design owner: interrupted/concurrent save oracle | Future mapping; chưa chạy |
| NFR-002 | PR-002, US-002, PR-003, US-003; STORY-002, STORY-003 | UC-003 | Test-design owner: read boundary và gate negative controls | Future mapping; chưa chạy |
| NFR-003 | PR-001, US-001; STORY-001 | UC-001 | Test-design/verification owners: compatibility và package checks | Future mapping; chưa chạy |

## 11. Appendix
### Impact and compatibility
| Surface | Before | After | Compatibility | Owner |
|---|---|---|---|---|
| Output map/validator/guidance | Aggregate mặc định `03-adr.md` | New scope `03-design.md`; ADR vẫn trong aggregate | Existing recorded canonical `03-adr.md` được giữ; conflict dừng | Terra; parent verify |
| CLI/context runtime | CLI setup/init/help; chưa có verified snapshot seam | Context save/read theo ADR-002/ADR-003 | Giữ setup/init; runtime mới cần package inclusion | Terra; parent verify |
| Shared workflow | Resume kiểm tra canonical state | Thêm check newest và save safe boundary | Không thay authority; chỉ dẫn không enforce mọi agent | Terra; parent review |
| Install/package | Installer không overwrite installation cũ | Ship runtime cần thiết cho install mới | Không tự upgrade/migrate existing kit; project metadata không vào package | Parent verification/delivery |

### Dependencies and ambiguities
| Item | Source/confidence | Owner and resolution frontier |
|---|---|---|
| Legacy compatibility, timestamped scope-local snapshots, CLI save/read | Native choices trong accepted PRD/HLD | Resolved HLD; không tự migrate hay thêm timer |
| Filename/schema/bounds/errors và exclusive publish | Architecture revision định nghĩa cụ thể; chưa có acceptance revision mới khi draft SRS này được chỉnh | Parent checkpoint architecture revision rồi SRS; TC/TASK/code vẫn phải đợi prerequisite |
| Fingerprints/freshness coverage | State + recorded artifact/source paths và explicit source_files, max128; Git HEAD; không toàn working tree | Parent review/test-design: verify exact coverage; CURRENT không chứng minh approval hoặc file ngoài tập |
| Safe-boundary và recovery | Save sau task/test/decision/blocker/phase checkpoint thực tế, state ghi trước; missing dùng bounded canonical discovery, invalid/stale chặn dependent action | Workflow guidance/test-design; không history body fallback hoặc invent acceptance |
| Canonical home conflict | Cả hai regular aggregate files trong cùng canonical feature directory là conflict; unsafe symlink bị từ chối | Validator tests; không auto rename/overwrite |
| Actual agent runtime compliance và real crash recovery | Chưa có evidence runtime | Parent verification; unit/subprocess evidence không được gọi là end-to-end |

### Acceptance criteria
- FR/NFR có nguồn, actor hoặc môi trường, observable outcome và independent oracle;
  edge cases không tạo test execution giả.
- Data, state transitions, validation, compatibility và authority đồng nhất với
  accepted PRD, ADR và epics; material ambiguity phải được xử lý tại checkpoint.
- Exact design/TC/TASK và native SRS acceptance là các checkpoint riêng; draft này
  không cấp quyền code hoặc xác nhận verification.
