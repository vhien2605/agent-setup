---
id: artifact-naming-session-continuity:architecture
status: IN_REVIEW
scope: artifact-naming-session-continuity
dependencies: [artifact-naming-session-continuity:product, artifact-naming-session-continuity:constraints]
traceability: []
---
# Architecture and detailed design — naming và continuity

**Frontier: architecture revision Proposed để giải quyết SRS review; bản HLD
trước đã Accept nhưng không bao phủ revision này. Architecture revision và epics
cần checkpoint lại; design/interfaces, SRS, TC và TASK chưa được Accept. Chưa
có quyền code. Không thêm dependency từ architecture sang SRS.**

## Purpose
Chốt kiến trúc cho PR-001..003 trong `02-prd.md`. Scope này bắt đầu theo output-map
hiện hành nên giữ home `03-adr.md` và stable artifact ID. Sau implementation,
scope tạo mới dùng `03-design.md`; không tự migrate canonical file đang có.
ADR vẫn là record trong aggregate, không phải tên bao quát mọi thiết kế.

## Ubiquitous language
**Snapshot** là bản tóm tắt session đã publish bền trong context folder, không là
spec hoặc approval. **Newest** là snapshot có timestamp UTC lớn nhất theo naming
contract; không dựa mtime. **Active scope** là scope được chỉ định rõ, không đoán
từ folder vừa sửa. **Resume** là rebuild context rồi kiểm tra quyền bước tiếp theo,
không tự thực thi pending action. **Canonical state** là `.sdlc/state/<scope>.json`;
**history** là các snapshot cũ không đọc contents mặc định.

Một agent ghi progress, agent khác đọc cùng scope là hai người dùng của cùng
storage boundary; không thêm bounded context/domain service hay deployment mới.

## Current state and drivers
| Driver | Evidence | Constraint | Decision impact |
|---|---|---|---|
| Tên ADR quá hẹp | Accepted PR-001/US-001; output map | Giữ chín docs và old accepted paths | Canonical mới design; validator chấp nhận legacy home hợp lệ |
| Timestamp/newest-only | PR-002/US-002, actual user correction | Không fixed latest file/folder, không full history reads | Metadata-only selection, đọc một snapshot |
| Có command test được | Native choice “CLI save/read” | Không runtime hook hoặc timer chưa cấp quyền | CLI adapter mỏng, Python module sở hữu storage/selection |
| Resume không vượt approval | PR-003/US-003, existing runtime contract | Snapshot là untrusted navigation data | Canonical validator vẫn là gate riêng |
| Installer bảo toàn existing kit | Terra preparation; installer policy | Không tự overwrite/install | Ship new runtime cho install mới; upgrade kit cũ không được tuyên bố tự động |

## Clarification log
| Question | Answer | Source | Status |
|---|---|---|---|
| Existing scopes có ADR path? | “Giữ tương thích tên cũ” | Native legacy-naming question | Resolved: không migrate tự động |
| Cách ghi/đọc context? | “CLI save/read” | Native context mechanism question | Resolved: CLI, không agent tự duyệt history |
| Snapshot layout? | “save theo thời gian thôi, k cần folder latest đâu…” | Actual user correction | Timestamped files trực tiếp trong scope folder |
| Ai code? | Terra code, parent orches/nghiệm thu | User delegation | Terra đợi accepted TASK/TC/design hashes |

## Context and boundaries
Agent gọi CLI Node hiện có; adapter truyền arguments/stdin sang Python bằng
argument array, không shell interpolation. Module context mới chịu trách nhiệm
scope/path/schema validation, selection, atomic storage và drift observation.
Validator canonical vẫn read-only, sở hữu artifact/approval/evidence checks.

Snapshot đầu vào và file repo đều không đáng tin: không execute command hoặc
next action từ JSON. Không gửi dữ liệu ra mạng. Không snapshot secrets/full chat.
Agent chọn đúng scope, dùng output làm navigation, sau đó mở canonical documents/
approval cần thiết và chạy gate tương ứng; exit 0 của context read không phải Accept.

## Decisions and alternatives
### ADR-001 — Tách canonical naming khỏi legacy identity
- Status: Proposed architecture revision; product compatibility choice đã Accept.
- Context: Aggregate chứa nhiều concerns nhưng tên hiện tại là ADR; old state/approval phụ thuộc path.
- Drivers: PR-001/US-001 và BR-001/BR-003.
- Options: Rename mọi project phá lịch sử; chỉ đổi README giữ nhầm nghĩa; new-name routing với legacy compatibility.
- Decision: New-scope canonical là 03-design.md; preserve valid recorded 03-adr.md old scopes, cùng feature-architecture contract và record IDs; không thêm migration command trong scope này.
- Grill basis: Dựa native answer “Giữ tương thích tên cũ”, chọn không migrate vì approval không thể sửa lại cho tiện naming.
- Rationale: Giải quyết user pain mà giữ stable artifact identity và khả năng resume work cũ.
- Consequences: Cần tests cho new/legacy/conflict; active guidance thống nhất tên mới; chỉ dẫn cho old scope phải theo state, không tạo file mới song song.
- Supersession: Không xóa/supersede lịch sử ADR của project khác; decision này chỉ điều chỉnh canonical naming policy mới.

### ADR-002 — Một module context phía sau CLI save/read
- Status: Proposed architecture revision; CLI approach được chọn qua native question.
- Context: CLI hiện chỉ setup/init/help; agent tự thao tác file dễ drift, hook theo tool call quá rộng.
- Drivers: PR-002/PR-003, newest-only và no-background-authority.
- Options: Guidance-only tự ghi file ít code nhưng khó đảm bảo selection; CLI có seam test được và reuse Python; daemon/hook tăng runtime coupling và chưa được cấp quyền.
- Decision: Thêm context save/read vào CLI; storage và selection trong .sdlc-kit/scripts/context.py; stdin JSON cho save, JSON output cho read, errors rõ qua stderr/nonzero; không auto execute next step.
- Grill basis: Dựa answer “CLI save/read”, chọn module nhỏ thay vì hook hoặc agent tự đọc history.
- Rationale: Hành vi I/O và giới hạn đọc kiểm tra được độc lập, không thêm dependency hoặc service.
- Consequences: package allowlist phải include module; workflow hướng dẫn agent gọi check-in; không thể buộc arbitrary agent/tool luôn tuân thủ chỉ bằng prose.
- Supersession: Không thay installer/validator authority; setup/init/help phải giữ behavior hiện tại.

### ADR-003 — Timestamp snapshots publish atomically, newest-only reads
- Status: Proposed architecture revision; chi tiết dưới đây chờ review và checkpoint.
- Context: User không muốn fixed latest và đọc tất cả history; crash có thể giữa write.
- Drivers: PR-002/US-002 và PR-003/US-003.
- Options: Mutable latest trái user preference; append full journal buộc replay; immutable timestamp snapshots cho một summary tự đủ navigation.
- Decision: Files UTC timestamp trực tiếp trong .sdlc/context/scope; scan filename metadata của active scope, chọn newest rồi đọc một body; publish qua temporary sibling và atomic operation, collision không overwrite, failed newest không fallback âm thầm.
- Grill basis: Dựa timestamp/newest-only corrections, chọn self-contained snapshots thay linked history chain.
- Rationale: Giữ recovery checkpoints mà không đọc lại decision history; saved snapshot chứa rationale hiện còn liên quan.
- Consequences: Save phải giới hạn JSON/pointers, containment/symlink checks và single-writer collision handling; read phát hiện missing/malformed/stale thay vì tự đoán. Crash trước publish chỉ còn snapshot trước, không phục hồi work chưa ghi.
- Supersession: Không có snapshot format production trước đây cần migrate; canonical approvals vẫn giữ riêng.

## Components and interfaces
| Component | Responsibility | Public seam | Inputs and outputs | Requirement |
|---|---|---|---|---|
| Output routing/validator | New-name routing, old-scope validation | Existing validate_project/validate_framework và output map | Canonical artifact records → checks, không sửa history | PR-001 |
| CLI adapter | Dispatch context commands, giữ setup/init | sdlc-kit context save/read | Explicit scope/project + stdin → JSON/stdout or stderr/nonzero | PR-002 |
| Context module | Bounded payload, snapshot publish/select, relevant drift | `save_snapshot` / `read_snapshot`; optional keyword `clock`; publish seam `publish_snapshot` | Validated payload → saved snapshot; newest → summary + freshness outcome | PR-002/PR-003 |
| Workflow agent | Check-in và persist tại safe boundaries | Shared start/resume/phase protocol | One newest snapshot + pointed canonical inputs → next authorized step | PR-003 |

Logical Python interfaces: `save_snapshot(project, scope, summary, *, clock=None,
publish=publish_snapshot)` trả saved envelope như CLI; `read_snapshot(project,
scope)` trả CURRENT hoặc STALE envelope như CLI. `publish` là declared dependency
seam cho atomic publication fault tests; default `publish_snapshot` thực hiện
hardlink contract bên dưới. Helper raise structured `ContextError` mang exit code
và public error code cho CLI mapping; không cần hidden test seam.

### CLI contract và error mapping — proposed

`sdlc-kit context save <scope> [--project <dir>]` nhận UTF-8 JSON stdin;
`sdlc-kit context read <scope> [--project <dir>]` không nhận input body.
Project mặc định là current directory, phải là directory hiện hữu. Existing
init/setup/help giữ hành vi cũ. Node adapter truyền argument array/stdin,
không qua shell; `.sdlc-kit/scripts/context.py` cũng có direct module CLI cùng
contract. Không lệnh nào tự tạo feature docs.

| Operation | Request | Success | Errors | Authorization | Compatibility |
|---|---|---|---|---|---|
| save | Scope hợp lệ, project, summary JSON stdin | JSON status SAVED và relative snapshot_path / exit 0 | Input/state sai hoặc thiếu / 2; I/O, collision, unsupported atomic publish / 4 | Local filesystem permission, không cấp approval | Thêm operation; setup/init giữ behavior |
| read | Scope hợp lệ, project; không stdin | JSON status CURRENT, relative snapshot_path và snapshot / exit 0 | Missing/unsafe/invalid / 2; stale / 3; I/O / 4 | Read navigation, không execute next_action | Snapshot schema_version 1 |
| read stale | Snapshot hợp lệ nhưng fingerprint hoặc HEAD thay đổi | JSON status STALE, relative snapshot_path, changed_paths / exit 3; không summary | Không được trình bày như current | Canonical revalidation trước dependent action | Không tự refresh hashes hoặc approval |
| validator | Canonical state/artifacts và approval/evidence | Kết quả gate hiện hữu | Context read không thay gate, không cấp Accept | Native user acceptance riêng | Existing validator contract giữ nguyên |

Mọi lỗi exit 2 hoặc 4 xuất một JSON object trên stderr với keys `status`,
`code`, `message`; `status` là `ERROR`, message không echo payload/secrets.
Codes: `USAGE` (arguments), `INVALID_INPUT` (JSON/schema/bounds/state),
`MISSING` (state/context/snapshot cần thiết), `UNSAFE_PATH` (containment hoặc
symlink), `IO_ERROR` (I/O), `COLLISION` (final đã tồn tại),
`ATOMIC_UNSUPPORTED` (hardlink/fsync không hỗ trợ). Exit 3 chỉ xuất stale
object trên stdout; no summary. `changed_paths` là các project-relative path
đã thay đổi, mất hoặc không còn regular file, sort lexical; thay đổi Git HEAD
biểu diễn bằng chuỗi đặc biệt `@git-head`. Path unsafe/symlink trong phép kiểm
tra là `UNSAFE_PATH` exit 2, không theo symlink. Các error codes là đề xuất
revision, không phải đã triển khai.

## Data and interactions
### Scope, paths và snapshot schema — proposed

Scope là ASCII lowercase slug `[a-z0-9]+(?:-[a-z0-9]+)*`, dài 1–64 ký tự.
Context, state và referenced files phải project-relative, contained; từ chối
absolute paths, `..`, symlink components và non-regular files. Không theo
symlink kể cả khi target nằm trong project. Dùng project root đã xác định,
kiểm tra an toàn khi mở/publish để tránh thay thế path giữa check và use; nếu
không bảo đảm được thì fail closed. JSON stdin, canonical state và snapshot
phải là UTF-8 hợp lệ và reject duplicate keys trong mọi object; summary và
snapshot reject unknown keys theo schema tương ứng. Boolean không được coi là số.

Save stdin tối đa **32768 bytes**, kể cả whitespace. Mỗi string tối đa 2048
Unicode characters, bao gồm non-null `task`; mỗi summary array tối đa 32 items
trừ `source_files` tối đa 64.
Required text phải không rỗng sau trim kiểm tra, nhưng giữ nguyên nội dung gốc.
Required lists có thể rỗng. Schema summary:

| Key | Required | Type và validation |
|---|---|---|
| `phase` | yes | String: canonical phase ID trong validator; phải bằng state.phase |
| `task` | yes | Nonblank string hoặc null |
| `completed`, `in_progress`, `blockers` | yes | Arrays của nonblank strings |
| `decisions` | yes | Array objects chính xác `{decision,rationale,source}`: ba nonblank strings; `source` là contained project-relative file pointer |
| `verification` | yes | Array objects chính xác `{command,status,evidence}`; command nonblank string, status `PASS`, `FAIL` hoặc `NOT_RUN`, evidence contained project-relative file pointer hoặc null |
| `next_action` | yes | Nonblank string, chỉ là đề xuất không thực thi |
| `source_files` | no | Array contained project-relative file pointers, tối đa 64 |

Khi save, pointer `source` và non-null `evidence` phải là existing regular nonsymlink
files với contained path components, không thuộc `.sdlc/context/`; null evidence
được phép. Validation chỉ kiểm tra path/file metadata, không mở file body. Chúng
không tự động trở thành fingerprint inputs, trừ khi thuộc state artifacts/state
source_files hoặc explicit `source_files`; chỉ mở body khi cần cho bước hiện tại
hoặc canonical verification. Không execute text/pointers. Người ghi chịu trách
nhiệm không đưa credentials/token/full chat vào summary; bounds/schema không
chứng minh đã redaction hoàn hảo.
Khi read, summary kiểm tra types/bounds, canonical phase ID và an toàn path nhưng
không đòi pointer chưa fingerprint vẫn tồn tại hoặc summary.phase bằng state.phase
hiện tại: những điều kiện thay đổi theo thời gian phải được canonical revalidation
hoặc fingerprint comparison xử lý, không biến thành lỗi schema của saved bytes.

Trước save, `.sdlc/state/<scope>.json` phải tồn tại, tối đa **131072 bytes**
khi đọc; quá giới hạn trả `INVALID_INPUT` exit 2. State là JSON object schema
version integer 1, không phải boolean, với matching scope, canonical phase và
summary.phase tương ứng; state có thể chứa additional fields hợp lệ theo existing
contract, không reject chỉ vì extra fields, nhưng validate an toàn các fields
được sử dụng;
state pending/unapproved vẫn có thể save nhưng không cấp approval. Fingerprint
bắt buộc là union unique của canonical state, paths trong `state.artifacts`,
`state.source_files` nếu có và summary `source_files` nếu có; tối đa **128**
files, mỗi file tồn tại, regular và nonsymlink khi save. Malformed state hoặc
đường dẫn không hợp lệ bị từ chối. Reject mọi path trong `.sdlc/context/` từ
`state.artifacts`, `state.source_files` và user `source_files`, kể cả scope hiện
tại hay scope khác; fingerprint collection không được mở snapshot history.
Canonical state/spec/test files là related inputs, không phải snapshot history.
Fingerprint của canonical state phải lấy từ chính bounded bytes đã parse, không
mở lại lấy bytes khác sau đó. Nếu state thay đổi trong lúc capture/publish, snapshot
đã ghi phải bị read phát hiện stale; không được gắn hash mới cho summary/state cũ.
Read cũng reject fingerprint path trong `.sdlc/context/` trước khi mở referenced
files, kể cả khi snapshot bị sửa. Mỗi file được hash SHA-256 bằng thư viện
chuẩn; không scan diff/body repo hoặc scope khác. Lấy Git HEAD hiện tại hoặc
null nếu non-git/unborn, không network. Git lỗi khác missing repo/unborn là I/O
error, không ngụy trang thành null.

Published snapshot là UTF-8 JSON object chính xác các keys `schema_version`
(exact integer 1, không phải boolean), `scope`, `saved_at`, `summary`, `repo`
(object chính xác `head`, null hoặc lowercase 40/64 hexadecimal Git HEAD),
`fingerprints` (nonempty object path → lowercase 64-char SHA-256, bắt buộc
chứa `.sdlc/state/<scope>.json`). Body tối đa **131072 bytes** trước publish
và khi read. `saved_at` chính xác là filename stem literal, ví dụ
`20261220T143012123456Z` cho `20261220T143012123456Z.json`; cùng calendar/UTC
validation áp dụng cho chuỗi này, không chấp nhận alternate ISO encoding hay mtime.
Snapshot không sao chép approval hoặc evidence làm authority.

### Selection, publication và freshness — proposed

File trực tiếp trong `.sdlc/context/<scope>/` có tên chính xác
`YYYYMMDDTHHMMSSffffffZ.json`: 8 chữ số ngày, `T`, 6 chữ số giờ, 6 chữ số
microseconds, `Z.json`; validate calendar UTC thực sự. Writer dùng UTC clock;
`clock` seam là callable trả aware UTC datetime. Read enumerate **tên** chỉ trong
active scope, bỏ qua temp và tên không đúng grammar/calendar; chọn timestamp lớn
nhất, không mtime và không enumerate scope khác. Đọc tối đa một body được chọn,
bounded 131072 bytes; parse/validate toàn bộ schema, matching scope và saved_at
so với filename trước khi so fingerprints. Newest có tên hợp lệ nhưng body
invalid thì lỗi, không mở body cũ hoặc fallback. Nếu không có valid filename,
trả `MISSING`; temp orphan không tự cleanup.

Save validate input và state → capture HEAD và fingerprints → serialize bounded
body → tạo unique temporary sibling độc quyền → ghi đủ và fsync content →
`publish_snapshot` dùng exclusive atomic hardlink `os.link(temp, final)` →
unlink đúng temp của invocation sau publish. Final tồn tại/cùng timestamp: một
writer thắng, writer khác `COLLISION`, không overwrite; timestamp khác có thể
publish đồng thời. Lỗi trước publish không tạo final chưa hoàn chỉnh. Nếu lỗi
unlink sau publish, final vẫn đã publish: trả I/O failure và báo outcome không
chắc chắn, không xóa final; caller phải read/revalidate, không tự retry giả định
chưa lưu. Unsupported hardlink/fsync fail rõ; không locks, history rewrite hoặc
destructive cleanup. Không hứa directory fsync portable hay power-loss durability.

Read so HEAD và từng stored fingerprint với current filesystem; missing hoặc
thay đổi nội dung nằm trong `changed_paths`, HEAD khác thêm `@git-head`. Không
refresh stored hashes/approvals. Nếu state file đổi thì stale; canonical state
không đổi thì tập fingerprint là tập capture tại save, không tuyên bố theo dõi
file ngoài tập đó hoặc untracked working-tree changes. Snapshot là untrusted:
CURRENT chỉ nói các fingerprints/HEAD đã so trùng, không chứng minh approvals,
evidence, full working tree hay tác vụ đã hoàn tất. Canonical validator và agent
vẫn revalidate các dependency/approval/evidence liên quan trước hành động.

Guidance check newest khi start/resume; missing context dẫn fresh-start canonical
discovery có giới hạn. Invalid/stale chặn action phụ thuộc cho tới khi liên quan
được revalidate và snapshot mới được save; không đọc history bodies để fallback.
Save sau actual task/test/decision/blocker/phase-state checkpoint, sau khi state
đã được ghi; không đợi riêng session end. CLI success không là test hoặc Accept.
Public CLI subprocess, `save_snapshot`, `read_snapshot`, `clock`, và
`publish_snapshot` là seams dự kiến; parent test-design chọn independent oracles.

## Failure modes and compatibility
Sai scope/path escape/symlink từ chối không ghi ngoài project; oversized/malformed
payload từ chối trước publish. Temp file không được xem là saved snapshot.
Timestamp collision hoặc concurrent writer không overwrite snapshot hiện có.
Newest committed malformed thì lỗi rõ, không silent fallback. Missing context là
fresh-start/frontier cần canonical discovery, không suy ra task hoàn thành.
Drift có thể yêu cầu revalidate hoặc reopen gate; progress cũ không được refresh
hash để hợp thức hóa acceptance.

Old recorded ADR path được giữ. Trong cùng canonical feature directory, nếu cả
`03-adr.md` và `03-design.md` là regular files, `validate_project` báo conflict,
dừng và yêu cầu xử lý thay vì chọn file tùy tiện; không rename/overwrite history.
Unsafe symlink không được dùng để né conflict. New-name routing và mọi
filename-specific validation/traceability tables phải nhận tên mới; legacy
recorded path hợp lệ vẫn được validate với `feature-architecture`, ADR IDs
không đổi. Không bulk rename historical smoke/
haiku docs; package không ship project state/context. Rollback code không đồng
nghĩa xóa saved history hay chấp nhận format mới bằng validator cũ.

## Quality attributes and risks
Read cost phụ thuộc filename enumeration của một scope, không contents toàn history;
chưa có latency SLA hoặc measured timing. Atomic publish bảo vệ saved snapshot,
không hứa recover memory chưa persist hoặc power-loss durability vượt fs semantics.
Filesystem/JSON/pointers là trust boundaries; static guidance không enforce mọi
agent runtime. No-dependency Python module giữ install footprint nhỏ.

## Readiness and risks
| Risk or gap | Impact | Mitigation | Owner | Status |
|---|---|---|---|---|
| Exact CLI/schema/error codes | SRS review thiếu oracle độc lập | Revision định nghĩa bounds/schema/exit mapping ở trên | Parent review | Proposed, awaiting architecture checkpoint |
| Collision/concurrency/atomicity | Could overwrite/torn snapshot | Exclusive hardlink, content fsync, failure semantics ở trên | Terra/parent | Proposed, awaiting checkpoint và fault tests |
| Drift coverage | Repo status text alone không bắt content edit | Fingerprint set, HEAD và stale output cố định ở trên | Parent review | Proposed, awaiting checkpoint; không bao phủ toàn working tree |
| Agent ignores instructions | Không universal auto-resume | State limits, protocol review, no unsupported assurance | Parent verification | Known limitation |
| Existing installed kit không overwrite | Update package chưa chắc cập nhật project | Document explicit update limitation; no surprise install | Parent delivery | Known limitation |

## Applicability
CLI là local interface, không HTTP/OpenAPI/database/event bus hay deployment mới;
do đó không tạo API spec/ERD/network diagram rời. Two output docs đủ HLD/epics,
không thêm numbered document. File-system threat model được review trong boundary/
failure sections; không claim scanner hoặc runtime integration đã thực thi.
Revision đề xuất preliminary detail để SRS có oracle; phase design/interfaces
còn checkpoint riêng, không bị architecture acceptance thay thế.

## Acceptance criteria
- ADR compare thực tế alternatives, cite actual choices và preserve old identity.
- Boundaries/names/seams đủ cho SRS derive requirements; unknown engineering details
  được chốt trước test-design/code thay vì để Terra tự đoán.
- Timestamp/newest-only không bị thay bằng fixed latest/history replay.
- Architecture acceptance không phải code acceptance hoặc proof crash recovery.
