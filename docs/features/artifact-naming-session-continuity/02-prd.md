---
id: artifact-naming-session-continuity:product
status: IN_REVIEW
scope: artifact-naming-session-continuity
dependencies: [artifact-naming-session-continuity:discovery]
traceability: []
---
# Business and product requirements — naming và continuity

**Frontier: business và product revision 2, chờ product checkpoint. Business
revision 1 đã Accept; approval cũ không bao phủ bytes bổ sung này.**

## Purpose
Chuyển discovery đã Accept thành mục tiêu và quy tắc cho hai delta: naming rõ
nghĩa và khôi phục ngữ cảnh công việc gọn, đáng tin qua session.
Thiết kế kỹ thuật/TC/TASK sẽ có checkpoint riêng trước khi Terra code.

## Document control
| Field | Value |
|---|---|
| Scope/version/owner | artifact-naming-session-continuity; product revision 2; parent drafts, user accepts |
| Sources | `01-discovery.md` đã Accept, `docs/project/overview.md`, `CONSTRAINTS.md`, actual continuity feedback |
| Approval location | `.sdlc/approvals/artifact-naming-session-continuity/04-business.json`; product revision cần checkpoint mới |
| Code ownership | Terra `ses_d6c0f2481ffedUZVAeYGBZq5XX`; hiện chỉ read-only preparation |

## Clarification log
| Question | Answer | Source | Status |
|---|---|---|---|
| Tên aggregate và phạm vi? | User chọn chuẩn bị rồi triển khai với hướng `03-design.md` | Intake và accepted Discovery | Resolved outcome; compatibility policy thuộc design |
| Context đọc/lưu thế nào? | Folder riêng `.sdlc/`, chỉ newest, snapshots theo thời gian, không fixed latest folder | Actual user replies được ghi trong `.sdlc/decisions/artifact-naming-session-continuity/` và Discovery | Resolved navigation intent; timestamp/atomicity thuộc design |
| Ai code/nghiệm thu? | Terra code; parent orches và kiểm thử rồi báo user | Actual delegation message; Discovery | Resolved trách nhiệm; native user acceptance vẫn bắt buộc |
| Project có tên cũ thì sao? | “Giữ tương thích tên cũ” | Native question trong phiên hiện tại | New scopes dùng tên mới; old scope giữ path/approval, không auto migration |

## Objectives and measures
| Objective | Baseline | Target | Measurement | Owner |
|---|---|---|---|---|
| Hiểu đúng aggregate thiết kế | `03-adr.md` đang chứa nhiều design concerns | Khi nghiệm thu scope: new-scope file dùng `03-design.md`, ADR vẫn có home bên trong, stories không bị di chuyển nhầm | Output-map, reference consistency và naming regression tests | Terra implement, parent verify |
| Continue ít lặp lại tìm hiểu | Có protocol resume nhưng chưa có timestamped context feature được verify | Khi nghiệm thu: agent bắt đầu từ newest của active scope, không đọc contents toàn history hoặc scope khác | Selection/read-boundary tests và instructions review; chưa có timing claim | Terra/parent |
| Không drift hoặc nhảy gate sau crash | Approval hiện có hash-bound checks | Saved progress không được phép tự cấp completion/approval; stale/invalid recovery báo rõ | Negative cases cho context/state drift và incomplete writes; real evidence | Parent verification/user accepts |

## Business requirements
| ID | Need | Source | Priority | Measure |
|---|---|---|---|---|
| BR-001 | Developer nhận diện đúng mục đích tài liệu aggregate | Discovery naming problem | Must: yêu cầu trực tiếp | New docs có tên rộng đúng nghĩa; active references không trỏ sai |
| BR-002 | Agent phiên mới tìm nhanh công việc tiếp theo và lý do | Discovery continuity/latest-only | Must: giảm rebuild | Newest summary có progress, decision rationale, verification, blockers, next step; không replay history |
| BR-003 | Chủ dự án tin được tiến độ và quyền hành động | Constraints authority/crash honesty | Must: không tạo false completion | Drift/incomplete checkpoint không làm phát sinh Accept hoặc claim test mới |

## Business rules
| Rule | Authority | Exceptions | Owner |
|---|---|---|---|
| Docs và session progress có home tách biệt | Actual user instruction, accepted context | Không thêm numbered feature doc thứ mười | Maintainer |
| Mặc định đọc một snapshot newest của active scope, không đọc history contents | Latest-only correction của user | Canonical references liên quan được mở khi cần xác minh/thực hiện bước hiện tại | Agent |
| Snapshot gắn thời gian, không fixed file/folder tên latest | Actual timestamp correction của user | Chưa có exception; không suy ra timer nền | Design/agent |
| Saved summary không thay canonical approval/spec/evidence | Governance, accepted constraints | Không exception cho crash/urgency | Parent/user |
| Terra chỉ code sau prerequisites; parent review và verify | User delegation và workflow | Không biến technical PASS thành user Accept | Parent/Terra |
| Giữ nguyên historical records và unrelated work | Constraints và accepted context | Migration cần thiết kế/quyền riêng | Parent/Terra |

## Users and outcomes
Maintainer tạo scope mới và nhận `03-design.md` với ADR là section/record.
Developer có scope cũ tiếp tục dùng canonical path đã ghi mà không đổi approval
lịch sử. Agent đang làm lưu một snapshot timestamped ở folder context của scope;
agent phiên mới chọn newest và đọc một bản để định hướng rồi mở đúng dependency
cần thiết. Nếu nội dung thiếu/hỏng hoặc repo đã drift, agent báo limitation và
không gọi task/test hoàn thành chỉ dựa vào summary.

## Product requirements and stories
| ID | Capability | BR | Priority | Acceptance |
|---|---|---|---|---|
| PR-001 | Naming mới và tương thích scope cũ | BR-001, BR-003 | Must: tránh break user work | New scopes dùng 03-design.md; old canonical ADR path vẫn hợp lệ, không tự rename hoặc sửa historical approval |
| PR-002 | Timestamped context write và newest-only read | BR-002 | Must: yêu cầu continuity | Snapshot trực tiếp trong .sdlc/context/scope, chứa tiến độ/rationale/verification/blocker/next action; selection không đọc nội dung history |
| PR-003 | Agent check-in và resume safety | BR-002, BR-003 | Must: tránh drift/false completion | Guidance bắt buộc chọn newest trước hành động; liên quan state/approval/hash được revalidate, thiếu/hỏng/stale báo rõ |

### US-001 — Dùng tên design không làm mất work cũ
- Source: PR-001, BR-001/BR-003; actual native choice giữ tương thích tên cũ.
- Actor: Developer tạo scope mới hoặc tiếp tục scope đã có ADR path.
- Goal: Nhận file naming dễ hiểu mà không mất canonical identity và acceptance lịch sử.
- Acceptance criteria: Khi tạo mới, routing/guidance dùng 03-design.md; khi resume scope cũ có 03-adr.md đã ghi, giữ path đó và revalidate như thường; không auto rename, overwrite hoặc rewrite approvals; nếu hai file conflict thì yêu cầu xử lý rõ thay vì chọn âm thầm.

### US-002 — Ghi checkpoint có thời gian và đọc đúng bản mới nhất
- Source: PR-002, BR-002; actual timestamp/newest-only corrections.
- Actor: Agent lưu progress và agent phiên kế tiếp đang làm cùng scope.
- Goal: Biết việc đang dở, lý do và next step với ít đọc lại.
- Acceptance criteria: Save tạo snapshot timestamped trong folder scope, không fixed latest file/folder; read chọn newest theo quy tắc thiết kế và chỉ đọc nội dung bản đó; scope khác/history contents không được mở mặc định; snapshot không hoàn tất hoặc malformed không được coi là recovery thành công.

### US-003 — Continue không vượt quyền hoặc tin progress stale
- Source: PR-003, BR-003; governance và accepted quality floor.
- Actor: Agent bắt đầu/continue scope sau đổi session hoặc crash.
- Goal: Tiếp tục đúng frontier từ saved checkpoint thay vì tự đoán.
- Acceptance criteria: Check-in instructions bắt buộc đọc newest, đối chiếu current repo và canonical state/approval cần thiết; next step được coi là đề xuất không phải quyền thực thi; missing/stale/invalid records báo rõ và không tự tạo Accept hoặc báo test đã chạy; chỉ recover việc đã persist, không suy ra thao tác trước crash chưa ghi.

## Validation and adversarial findings
| Finding | Severity | Disposition | Evidence |
|---|---|---|---|
| Rename tất cả sẽ làm sai historical accepted paths | High | Giữ old-path compatibility; không migration tự động | User chọn “Giữ tương thích tên cũ”; US-001 |
| Chọn newest bằng mtime hoặc đọc hết history làm sai mục tiêu | High | Design phải có deterministic timestamp selection và read-boundary tests | US-002; timestamp/newest-only corrections |
| Tin progress thay approval là gate bypass | Blocking nếu xảy ra | Canonical approval vẫn kiểm tra riêng; negative TC trước code | US-003; constraints |
| Hook/timer chưa chốt, crash trước persist không recover được | Scope limitation | Không tự thêm daemon; chỉ hứa saved-checkpoint recovery | Discovery exclusions; cần user/design nếu mở rộng |

Parent thực hiện phân tích này từ baseline và phản hồi thật; Terra góp read-only
technical risk review, chưa phải independent post-code review hoặc test execution.

## Impact assessment
| Surface | Current | Proposed | Blast radius | Risk | Owner |
|---|---|---|---|---|---|
| Output naming | 03-adr aggregate và hard-coded checks | New 03-design; old scope compatibility | MEDIUM: nhiều source refs nhưng không đổi dữ liệu người dùng | Reference drift; kiểm tra mapping/links | Terra/parent |
| Session context | Protocol bằng lời và canonical state | Timestamp snapshot storage/selection public seam | MEDIUM: thêm runtime file I/O, chỉ project/scope-local | Torn writes/path traversal/collision; fail-safe design và TC | Terra/design |
| Agent workflow | Start/resume đã check state | Thêm mandatory newest-context check-in | HIGH: guidance dùng chung nhiều phases/runtimes | Context bị hiểu là approval; user phải duyệt blast radius này tại product checkpoint | User/parent |
| Packaging/install | Allowlist runtime, no overwrite | Thêm runtime cần thiết, loại project context khỏi npm | MEDIUM: ảnh hưởng phân phối | Không claim npm upgrade tự migrate existing installs | Terra/verification |

## Scope and exclusions
Include PR-001..003 và test chứng minh naming compatibility, newest-only content
read, fail-safe persistence/resume. User acceptance product bao gồm HIGH impact
guidance thay đổi cho toàn workflow, không phải quyền sửa agent/provider config.
Không tự migrate scope cũ, không timer/hook nền, không copy transcript, không đọc
toàn lịch sử, không auto-install/commit/publish/approve. Chi tiết format/schema,
atomicity/concurrency và public CLI/API thuộc design, phải chốt trước TC/TASK.

## Acceptance criteria
- BR có nguồn, priority và measure kiểm tra được, không đặt ROI/latency giả.
- Quy tắc latest-only và timestamp lưu đúng phản hồi thực tế, không mặc định timer.
- Existing approval safeguards không bị giảm để dễ resume.
- Business approval cũ chỉ bao phủ revision 1; product sections và các kết luận
  business còn áp dụng cần được duyệt lại trong toàn bộ snapshot revision 2 này.
- PR/US truy BR và có success/error outcomes; HIGH guidance blast radius cần
  native human acceptance trước phase tiếp theo.
