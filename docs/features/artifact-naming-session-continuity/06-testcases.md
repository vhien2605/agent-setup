---
id: artifact-naming-session-continuity:test-design
status: IN_REVIEW
scope: artifact-naming-session-continuity
dependencies: [artifact-naming-session-continuity:requirements, artifact-naming-session-continuity:architecture, artifact-naming-session-continuity:epics]
traceability: []
---
# Test design — naming và session continuity

Revision 2 bổ sung TC-007 từ reproduction có thật khi chuẩn bị checkpoint source;
revision 1 đã Accept nhưng không bao phủ bổ sung này.

## Purpose
Thiết kế kiểm thử trước code cho accepted `05-srs.md`, `03-adr.md` và
`04-epics.md`. Các case và commands dưới đây là **planned, NOT_RUN**; không
phải RED/GREEN, evidence thực thi hay acceptance. Không sửa accepted inputs để
thêm backward links; mapping đi từ tài liệu này.

## Strategy and test seams
Terra sở hữu automation theo slices; parent review/verify và user quyết định
native checkpoint. Dùng fixture project riêng, dữ liệu tổng hợp, filesystem thật;
không đụng `.sdlc/smoke/`, history hoặc work của user. Tất cả expected values
lấy từ SRS/ADR, không lấy từ thuật toán implementation.

- Naming dùng `validate_project`/`validate_framework` và output map thật.
- Context dùng public `save_snapshot(project, scope, summary, *, clock=None,
  publish=publish_snapshot)`, `read_snapshot(project, scope)` và CLI subprocess;
  `clock` cố định thời gian, `publish` là seam được duyệt để inject lỗi/điều phối
  publish. Không mock business collaborators.
- Quan sát body opens và enumeration bằng Python audit hook hoặc spy tại
  filesystem-open boundary trong process cô lập; instrument cả `open`/`os.open`
  và directory enumeration phù hợp runtime, ghi path và không đọc thay program.
  Không thêm private read helper chỉ để test. Metadata check không đồng nghĩa
  body open; canonical state/artifact fingerprint reads là related inputs hợp lệ.
- Boundary bytes được đo trên **UTF-8 bytes thực tế** sau serialization, kể cả
  braces, keys, escaping và whitespace. Tạo JSON hợp lệ tối thiểu rồi thêm
  whitespace hợp lệ bên ngoài object để đạt đúng size; xác nhận length độc lập
  trước khi gọi. Snapshot test read tương tự pad toàn bộ valid JSON body; không
  cho rằng kích thước một field bằng tổng kích thước JSON.
- Linux là môi trường hiện tại; tests cô lập subprocess và filesystem. Không
  tuyên bố Windows, OpenCode/Claude cross-session, power-loss durability hoặc
  agent tuân thủ hướng dẫn end-to-end từ unit/subprocess tests.

## Test cases
### TC-001 — New/legacy design home và conflict không phá lịch sử
- Requirements: FR-001, NFR-003, EC-005; PR-001, US-001, STORY-001; ADR-001.
- Priority: Must — tránh phá canonical identity và approval cũ.
- Type: Compatibility, negative, state.
- Preconditions: Fixture project riêng; state legacy có recorded `03-adr.md` và approval bytes fixture; fixture new scope tách riêng.
- Data: New default `03-design.md`; legacy `03-adr.md` contract `feature-architecture`; hai regular files cùng canonical feature directory; biến thể một path là symlink không an toàn.
- Steps: 1. Inspect output map và active guidance của new scope. 2. Validate fixture legacy và snapshot bytes path/approval trước và sau. 3. Tạo file `03-design.md` cạnh legacy rồi gọi `validate_project`. 4. Chạy biến thể symlink; kiểm tra filename-specific validation và ADR traceability với new name.
- Expected result: New home là `03-design.md`; legacy recorded home hợp lệ được chấp nhận dưới contract cũ mà không đổi bytes/path; hai regular files báo conflict và không rename/overwrite; unsafe symlink bị từ chối; standalone ADR IDs giữ nguyên, không tự tạo docs.
- Oracle: FR-001, EC-005 và ADR-001 quy định tên, conflict, compatibility; so sánh byte-for-byte với fixture trước action, không so sánh theo code routing.
- Automation: Planned `tests/test_validation.py`, Terra; `python3 -m unittest discover -s tests -p test_validation.py -q`; NOT_RUN.

### TC-002 — Save schema, boundaries và pointer safety
- Requirements: FR-002, NFR-001, NFR-002; PR-002, US-002, STORY-002; ADR-002, ADR-003.
- Priority: Must — input sai hoặc path unsafe không được publish.
- Type: Positive, negative, boundary, security.
- Preconditions: Project fixture có `.sdlc/state/demo.json` schema_version integer 1, scope `demo`, phase `design`, artifacts/source files regular; source/evidence pointers cần thiết tồn tại; clock UTC fixed `2026-12-20T12:00:00.000000Z`.
- Data: Summary `phase=design`, `task=null`, `completed=[]`, `in_progress=[]`, `blockers=[]`, `decisions=[]`, `verification=[]`, `next_action=review`; valid JSON đúng 32768 bytes và 32769 bytes bằng whitespace sau object. Variants: scope uppercase, 64/65 chars; string 2048/2049 chars; array 32/33 items và source_files 64/65; 128/129 unique fingerprint files tính cả state; state 131072/131073 bytes; null evidence, valid decision source/evidence; duplicate keys stdin/state, unknown summary key, bool/wrong type, blank text, phase mismatch, thiếu state, absolute/traversal/symlink/missing pointer và `.sdlc/context/` paths từ mỗi nguồn state/summary.
- Steps: 1. Gọi public save và CLI với fixture hợp lệ, kiểm tra envelope/file/schema và stored state/artifact/source fingerprints. 2. Với từng boundary, reset fixture, đo actual input/state byte size rồi gọi save. 3. Lặp các invalid variants, chụp danh sách và bytes published files trước/sau; theo dõi pointer metadata vs body opens.
- Expected result: Hợp lệ nhận `SAVED`, exit 0, file `20261220T120000000000Z.json`, `saved_at` cùng stem; no fixed latest; state chưa approved vẫn save nhưng không tạo approval. 32768 bytes hợp lệ được nhận, 32769 bị `INVALID_INPUT` exit 2; state 131072 bytes hợp lệ được nhận, 131073 bị `INVALID_INPUT`; các limit đúng bound hợp lệ, vượt bound bị reject. Wrong schema/duplicate/phase mismatch là `INVALID_INPUT`; missing state là `MISSING`; unsafe paths là `UNSAFE_PATH`, exit 2; invalid không publish/overwrite. Pointer source/evidence được kiểm tra metadata mà không mở body trừ khi chúng thuộc fingerprint set. Errors JSON stderr không echo secrets.
- Oracle: FR-002, RULE-002 và ADR-002/ADR-003: explicit byte/count limits, schema, error mapping và fixed UTC filename; dùng filesystem bytes độc lập để xác nhận không ghi đè.
- Automation: Planned `tests/test_context.py`, Terra; `python3 -m unittest discover -s tests -p test_context.py -q`; NOT_RUN.

### TC-003 — Chọn newest theo filename, chỉ đọc một body
- Requirements: FR-003, NFR-002, EC-003; PR-002, US-002, STORY-002; ADR-003.
- Priority: Must — không replay history hoặc âm thầm fallback.
- Type: Positive, negative, boundary, privacy.
- Preconditions: Fixture active scope `demo`, scope khác `other`, valid state/fingerprints; observer tại filesystem-open và enumeration boundary trong subprocess cô lập.
- Data: Hai valid bodies `20261220T120000000000Z.json` và `20261220T120001000000Z.json`; đặt mtime file cũ mới hơn file mới. Thêm temp sibling, `20261320T120002000000Z.json` calendar invalid và tên nonconforming; scope khác có snapshot. Variants newest malformed/duplicate keys, wrong scope, saved_at mismatch, thiếu own-state fingerprint, schema_version boolean, body JSON padded đúng 131072/131073 bytes.
- Steps: 1. Gọi read, ghi file body opens và directory enumeration; đo length fixture bytes. 2. Thay newest bằng từng invalid variant, gọi read lại; không sửa file cũ. 3. Để scope trống chỉ có temp/nonconforming, gọi read.
- Expected result: Read trả CURRENT exit 0 với snapshot `20261220T120001000000Z.json`, bất kể reversed mtime; chỉ body file mới được mở, không mở body cũ hay enumerate/đọc scope khác. Invalid newest báo `INVALID_INPUT` exit 2, không fallback; 131072-byte valid body được nhận, 131073 bị reject. Temp/nonconforming bị bỏ qua; không filename hợp lệ là `MISSING` exit 2.
- Oracle: Hai timestamp literal cho thứ tự UTC độc lập; ADR-003 và FR-003 định nghĩa one-body read, schema và size, audit log là quan sát I/O chứ không là tính toán selection của implementation.
- Automation: Planned `tests/test_context.py`, Terra; focused unittest command ở TC-002; NOT_RUN.

### TC-004 — Exclusive publication, collision và interruption
- Requirements: FR-002, FR-003, FR-004, NFR-001, EC-001, EC-002; PR-002, US-002, STORY-002; ADR-003.
- Priority: Must — không overwrite hoặc coi incomplete checkpoint đã publish.
- Type: Concurrency, failure injection, crash boundary.
- Preconditions: Linux fixture filesystem hỗ trợ hardlink/fsync; public `clock` và `publish` seams; subprocess child controllable với synchronization tại declared publish seam.
- Data: Hai writers cùng fixed UTC timestamp, payload khác nhau; lần khác hai timestamp khác nhau. Inject lỗi trước link và unsupported publication; simulate unlink failure sau successful link. Child báo đã sẵn sàng ngay trước publish rồi parent terminate child.
- Steps: 1. Chạy hai writers đồng bộ cùng timestamp, ghi nhận envelopes/errors và bytes final. 2. Lặp với timestamp khác nhau. 3. Inject lỗi publish trước link và unsupported; so sánh final trước/sau. 4. Thực sự terminate child sau signal sẵn sàng và trước link; sau đó read scope. 5. Simulate unlink failure sau link; inspect final và error.
- Expected result: Cùng timestamp đúng một success, một `COLLISION` exit 4, final là bytes của winner không overwrite; timestamps khác có thể cùng success. Simulated pre-publish fault/unsupported trả exit 4, không tạo incomplete final; child termination thực tế trước publish không tạo final, temp bị bỏ qua, không claim progress chưa publish. Simulated post-publish unlink failure báo `IO_ERROR` exit 4 với outcome không chắc chắn, final hoàn chỉnh được giữ, không auto retry/xóa.
- Oracle: FR-002, EC-001/EC-002 và ADR-003 quy định exclusive link, temp và error; barrier/parent termination xác định vị trí interruption độc lập với kết quả implementation. Đây là process termination test, không phải power-loss hoặc agent-session crash end-to-end.
- Automation: Planned `tests/test_context.py`, Terra; focused unittest command ở TC-002; NOT_RUN. Nếu môi trường không hỗ trợ process control/hardlink thì báo BLOCKED, không thay bằng PASS simulated.

### TC-005 — Freshness và canonical authority độc lập
- Requirements: FR-003, FR-004, NFR-002, EC-004; PR-003, US-003, STORY-003; ADR-003.
- Priority: Must — CURRENT không được biến thành approval.
- Type: State, negative, security.
- Preconditions: Isolated Git fixture có HEAD và state `demo` pending/unapproved; snapshot fingerprints state + artifact + state.source_files + explicit source_files; public read và canonical validator.
- Data: Thay nội dung state hoặc một tracked source; xóa tracked file; đổi HEAD; thay tracked file bằng symlink; đưa `.sdlc/context/demo/...` hoặc `.sdlc/context/other/...` vào state artifacts/source_files, user source_files hoặc snapshot fingerprint; snapshot summary giả nói đã Accept; state thay đổi sau capture trước publish qua seam.
- Steps: 1. Save và read baseline. 2. Với từng variant phục hồi fixture, thay đúng một input rồi read. 3. Đổi đồng thời hai paths và HEAD để kiểm tra ordering. 4. Chạy canonical validator với summary giả và missing/stale approval. 5. Quan sát opens: context paths bị reject trước khi body mở; kiểm tra state capture race bằng declared publish seam.
- Expected result: Baseline CURRENT không là approval. State/source/head thay đổi hoặc tracked file bị xóa cho STALE exit 3 stdout chỉ status/snapshot_path/lexically sorted changed_paths, `@git-head` cho HEAD và không summary; symlink trả `UNSAFE_PATH` exit 2, không follow. Context fingerprint paths bị từ chối trước body read. State đổi sau capture tạo snapshot được phát hiện stale khi read. Missing/stale canonical approval vẫn BLOCKED dù summary claim Accept hoặc read CURRENT; không có approval được tạo hoặc hash cũ refresh. Missing context dẫn bounded canonical discovery theo guidance, không suy ra completed task.
- Oracle: FR-003/FR-004, EC-004 và ADR-003 chỉ định exact change markers, error/authority behavior; fixture bytes/known Git HEAD và validator result là quan sát độc lập.
- Automation: Planned `tests/test_context.py` và `tests/test_validation.py`, Terra; focused unittest commands TC-001/TC-002; parent inspect shared guidance; NOT_RUN.

### TC-006 — CLI, package, install và shared guidance
- Requirements: FR-001, FR-004, NFR-003; PR-001, PR-003, US-001, US-003, STORY-001, STORY-003; ADR-001, ADR-002.
- Priority: Must — giữ compatibility và đảm bảo feature được phân phối mà không tiết lộ project metadata.
- Type: Integration, compatibility, privacy, documentation.
- Preconditions: Linux, Node >=18, Python >=3.10; isolated source/package/project fixtures, existing project files; npm và dependencies sẵn có. Không cài dependency mới hoặc cài vào project user.
- Data: `context save/read demo --project <fixture>` cùng valid stdin; direct module CLI; init/help và existing installation; npm tarball file list; workflow và governance guidance.
- Steps: 1. Chạy CLI subprocess save/read và direct module CLI, kiểm stdout/stderr/exit theo ADR. 2. Chạy existing setup/init/help compatibility/no-overwrite trong fixture. 3. `npm pack --dry-run --json`, inspect allowlist cho `context.py`, loại `.sdlc/` context/state/approval/evidence; dùng isolated fixture package/install tests đã có để xác nhận runtime có mặt. 4. Review shared guidance: start/resume newest-only; missing/invalid/stale và canonical revalidation; save sau actual safe boundaries/state write; không auto-approve/execute.
- Expected result: CLI success/error envelopes và exit đúng contract; init/help và project bytes được bảo toàn, repeat install từ chối overwrite; package chứa runtime cần thiết nhưng không chứa project metadata. Guidance mô tả các guard và không hứa enforcement toàn runtime; không có auto timer, migration, commit, push, install hoặc publish vào project thật.
- Oracle: ADR-001/ADR-002/ADR-003, FR-004, NFR-003 và `CONSTRAINTS.md`; compare package manifest và fixture bytes độc lập. Documentation inspection không chứng minh real agent compliance.
- Automation: Planned `tests/test_installation.py`, `tests/test_context.py`, `tests/test_validation.py` và parent manual guidance review; focused unittest, `npm pack --dry-run --json`; NOT_RUN.

### TC-007 — Checkpoint source không nhầm literal của validator là draft document
- Requirements: NFR-003; supporting implementation-gate compatibility cho TASK-001, không thêm user-facing feature.
- Priority: Must — không thể checkpoint actual changed validator source nếu bị parse như document draft.
- Type: Validator regression, positive/negative controls.
- Preconditions: Existing `file` contract format text; fixture source chứa literal regex xử lý các placeholder token; Markdown contract và invalid-document fixture độc lập.
- Data: Chính `.sdlc-kit/scripts/validate.py` baseline bị `file` contract từ chối vì literal PLACEHOLDER regex của nó; regular nonempty source fixture chứa cùng loại literal; empty text; Markdown có placeholder unfinished.
- Steps: 1. Reproduce source rejection qua public validate_artifact/validate_project và retain log. 2. Sau minimal correction, validate same unchanged valid source bytes với file contract. 3. Kiểm tra empty file vẫn fail và unfinished Markdown vẫn fail; rerun existing document-content negative controls.
- Expected result: Plain source `file` contract kiểm tra contained regular/nonempty text, không chạy heuristic Markdown placeholder lên literal của source; Markdown và applicable structured-document contracts giữ placeholder controls hiện tại. Không omit source khỏi artifact set, không sửa literal/regex hoặc giảm assertions để né gate.
- Oracle: Generic file contract dùng cho actual executable source theo implementation protocol; nguồn validator tự chứa token cần phát hiện không phải unfinished deliverable. Byte-for-byte source fixture và document negative-control result độc lập chứng minh correction có giới hạn.
- Automation: Planned `tests/test_validation.py`, Terra, trong TASK-001; focused validator unittest. Baseline reproduction thực tế ở `.sdlc/evidence/artifact-naming-session-continuity/changed-source-contract-repro.json`; đây chưa là TDD RED và chưa có correction/test source được viết.

## Boundary and failure analysis
| Boundary or failure | Expected behavior | TC | Oracle |
|---|---|---|---|
| New/legacy/both homes, symlink | New default, old unchanged, both conflict, unsafe rejected | TC-001 | FR-001, EC-005 |
| Payload 32768/32769, state 131072/131073; strings/arrays/files bounds | Inclusive limits accepted nếu còn hợp lệ; vượt limit rejected trước publish | TC-002 | FR-002, ADR-003 |
| Duplicate keys, invalid type, missing/unsafe/context pointer | Structured exit 2; không open history hay publish | TC-002, TC-005 | RULE-002, ADR-003 |
| Timestamp order/reversed mtime, temp, invalid newest | Newest valid filename body only; invalid newest error, không fallback | TC-003 | FR-003, EC-003 |
| Snapshot body 131072/131073 bytes | Valid 131072 đọc được; 131073 rejected | TC-003 | FR-003, ADR-003 |
| Concurrent collision, interrupted write, post-link cleanup | No overwrite/partial final; uncertainty sau publish được báo rõ | TC-004 | EC-001, EC-002, ADR-003 |
| Tracked file/head drift, missing, symlink, false approval | STALE/UNSAFE_PATH theo contract; canonical gate vẫn chặn | TC-005 | EC-004, FR-004 |
| Package, repeat install và guidance | Required runtime ship, metadata exclude, không overwrite, authority giữ nguyên | TC-006 | NFR-003, FR-004 |
| Source literal bị heuristic doc từ chối | File-source accepted, empty/doc placeholder vẫn rejected | TC-007 | Implementation protocol và baseline reproduction |

Không có token expiry, HTTP authentication hay network retry trong local CLI;
không dựng trường hợp tích hợp không tồn tại. Filesystem denial/I/O và explicit
retry sau uncertain publish được kiểm tra theo TC-004, không tự xóa orphan.

## Coverage and environments
| Environment | Prerequisites | Command or method | Limitations |
|---|---|---|---|
| Linux isolated Python unittest | Existing Python runtime, fixture Git/Node, filesystem hardlink/fsync | `python3 -m unittest discover -s tests -p test_context.py -q`; tương tự `test_validation.py` và `test_installation.py` | Future tests chưa tồn tại; NOT_RUN |
| Full regression | Existing project dependencies và package scripts | `npm test` | Baseline riêng không chứng minh feature; NOT_RUN cho feature |
| Python strict typecheck | Existing `/tmp/opencode/sdlc-typecheck-d8ypegrw/bin/mypy`, config `pyproject.toml` | `/tmp/opencode/sdlc-typecheck-d8ypegrw/bin/mypy` | Temporary environment có thể mất; missing tool BLOCKED, không tự install; NOT_RUN |
| Package payload | Existing npm, package config | `npm pack --dry-run --json` | Chỉ inspect payload; không publish; NOT_RUN |
| Guidance/actual runtime | Parent reviewer, shared workflow texts | Manual inspect guidance; real cross-session verification cần authority/environment riêng | Không claim actual OpenCode/Claude session hoặc Windows coverage |

## Coverage map
| Source path or seam | TC | Coverage gap |
|---|---|---|
| `.sdlc-kit/contracts/output-map.json`, `.sdlc-kit/scripts/validate.py`: public validation | TC-001, TC-005, TC-007 | Baseline source-contract defect reproduced; correction/tests chưa chạy |
| `.sdlc-kit/scripts/context.py`: `save_snapshot`, `read_snapshot`, `clock`, `publish_snapshot` | TC-002, TC-003, TC-004, TC-005 | Linux planned; no power-loss guarantee |
| `.sdlc-kit/bin/sdlc-kit.mjs`, direct module CLI | TC-002, TC-003, TC-006 | Cross-runtime user session not verified |
| `package.json`, `.sdlc-kit/scripts/install.py` | TC-006 | Existing installed kit not automatically upgraded |
| `.sdlc-kit/workflows/README.md`, governance guidance and relevant references | TC-005, TC-006 | Manual inspection cannot enforce arbitrary agent behavior |

## Requirement traceability
| Requirement | US | TC | Coverage gap |
|---|---|---|---|
| FR-001, EC-005 | US-001 | TC-001, TC-006 | Planned; no execution |
| FR-002 | US-002 | TC-002, TC-004 | Planned; no execution |
| FR-003, EC-003 | US-002 | TC-003, TC-005 | Planned; no execution |
| FR-004, EC-004 | US-003 | TC-005, TC-006 | Guidance inspection is not real-session assurance |
| NFR-001, EC-001, EC-002 | US-002 | TC-002, TC-004 | Process termination is not power-loss proof |
| NFR-002 | US-002, US-003 | TC-002, TC-003, TC-005 | Audit boundary requires Linux runtime verification |
| NFR-003 | US-001 | TC-001, TC-006, TC-007 | Package/fixture/source-checkpoint checks planned; supporting defect correction requires fresh TC acceptance |

## Acceptance criteria
- Mỗi FR/NFR/EC map tới case có expected result và oracle độc lập; mọi fixture
  sử dụng synthetic data, không có acceptance/evidence giả.
- Sai newest, đọc history, ghi đè, stale authority và package leak đều có negative
  control; no additional test-only production seam.
- Actual RED/GREEN, typecheck, package, process interruption và runtime assurance
  chỉ được ghi khi thật sự chạy; SRS/design acceptance không cấp quyền code.
