---
id: artifact-naming-session-continuity:discovery
status: IN_REVIEW
scope: artifact-naming-session-continuity
dependencies: [artifact-naming-session-continuity:context, artifact-naming-session-continuity:constraints]
traceability: []
---
# Discovery — naming và continuity

## Purpose
Làm rõ hai cải tiến framework: tên aggregate phản ánh đúng nội dung và agent
tiếp tục công việc qua session/crash mà không đọc lại toàn bộ lịch sử.
Baseline và quality floor ở `docs/project/overview.md`, `CONSTRAINTS.md`.
Discovery này chưa duyệt design, chưa giao quyền code hay tự nghiệm thu.

## Problem and stakeholders
Người dùng nhận thấy tên ADR quá hẹp cho file chứa nhiều loại nội dung thiết kế.
Source hiện hành xác nhận `03-adr.md` chứa domain, architecture, quyết định, LLD,
interfaces; stories vẫn có home riêng trong PRD/epics, không cần dồn vào design.
Người dùng cũng muốn biết tiến độ session và continue dễ dàng sau chuyển session
hoặc crash, nhưng phản đối đọc tất cả history vì tốn thời gian.

Người dùng sở hữu quyết định và acceptance. Agent phiên mới cần biết việc đang
dở, lý do quyết định, test đã chạy, blocker và bước tiếp theo. Maintainer cần
không phá canonical paths/approval của project cũ. Parent agent điều phối,
review/verification; Terra thực hiện code sau khi prerequisite được Accept.
Thành công phải quan sát được qua naming nhất quán, chọn đúng snapshot mới nhất,
read boundary giới hạn và resume không vượt approval — không bằng một câu “đã nhớ”.

## Clarification log
| Question | Answer | Source | Status |
|---|---|---|---|
| Chuẩn bị prerequisite rồi triển khai, với scope standard và tên `03-design.md`? | “Chuẩn bị rồi triển khai” | Native intake của phiên hiện tại | Resolved scope; không phải approval cho code |
| Context onboarding đã đủ? | User yêu cầu folder trong `.sdlc/` riêng với docs và agent phải check mỗi khi làm | `.sdlc/decisions/artifact-naming-session-continuity/onboarding-feedback-01.json` | Incorporated; context sau sửa đã Accept |
| Agent cần đọc bao nhiêu? | “nó chỉ cần đọc các latest thôi, k cần tất cả tránh việc long timing” | `.sdlc/decisions/artifact-naming-session-continuity/onboarding-feedback-02.json` | Latest của scope hiện tại; không replay history |
| Mức cập nhật live cần thế nào, khi CLI hiện chỉ có setup và chưa có continuity entry? | “save theo thời gian thôi, k cần folder latest đâu, rồi agent nó tự biết lúc nào là mới nhất” | Native question về mức cập nhật live trong phiên hiện tại | Timestamped snapshots trực tiếp trong folder scope; không dùng fixed latest file/folder; timer nền chưa được yêu cầu rõ |
| Ai thực hiện code? | “phần code hãy giao terra làm, bạn orches, nghiệm thu xong thì báo tôi” | User message trong phiên hiện tại | Terra đã nhận handoff read-only; chỉ code sau design/TC/TASK |

Không ghi nhận thêm interview hoặc chấp thuận giả. Chi tiết migration, timestamp
ordering/collision và public seam sẽ được hỏi/chốt tại design trước code.

## Existing system and evidence
| Surface | Observation | Evidence | Impact |
|---|---|---|---|
| Output routing | Chín feature docs, `03-adr.md` trước epics/SRS | `.sdlc-kit/contracts/output-map.json` | Đổi tên nhưng không đổi thứ tự/số lượng hoặc xóa ADR record |
| Active references | README và workflow trỏ nhiều chỗ tới tên cũ | `README.md`, output map | Cần nhất quán map/guidance/checks; tránh rename dữ liệu lịch sử |
| CLI | Chỉ setup/init/help | `.sdlc-kit/bin/sdlc-kit.mjs` | Chưa thể tuyên bố đã có lệnh persist/resume |
| Existing resume protocol | Đã có rehash, prerequisites và native gate | `.sdlc-kit/workflows/README.md`, runtime-state contract | Reuse approval/state; context chỉ là navigation summary |
| Check baseline | 73 tests và framework validator PASS | `.sdlc/evidence/artifact-naming-session-continuity/baseline-tests.log`, `framework.log` | Baseline không chứng minh continuity mới |
| Control fixtures | 29 validator tests PASS, bao gồm stale/missing approval và malformed state | `constraints-controls.log` cùng evidence folder | Giữ controls khi thêm context |
| Terra preparation | Read-only, chỉ ra hard-coded naming và installer không overwrite | Subagent handoff `ses_d6c0f2481ffedUZVAeYGBZq5XX` | Cần design compatibility; không suy ra đã code/test |

## Options and recommendation
| Option | Benefits | Costs and risks | Disposition |
|---|---|---|---|
| Giữ `03-adr.md`, chỉ giải thích trong README | Ít thay đổi | Tên tiếp tục gây hiểu nhầm đúng như user phản ánh | Không chọn cho new scopes |
| Đổi aggregate thành `03-design.md`, giữ ADR là record/section | Phản ánh nội dung rộng hơn; không thêm docs | Phải cập nhật routing/validation và xử lý old path có kiểm soát | Khuyến nghị theo intake đã chọn |
| Timestamp snapshots trong `.sdlc/context/<scope>/`, đọc newest only | Có recovery checkpoint và lịch sử mà không replay | Cần timestamp ordering, atomic writes, bounded selection và stale handling | Chọn hướng theo phản hồi user; seam/format chốt ở design |
| Fixed `latest` file/folder | Lookup trực tiếp | Không phù hợp chỉ dẫn mới của user | Không chọn |
| Đọc full history hoặc copy transcript | Nhiều thông tin | Tốn thời gian, dễ drift/leak; trái latest-only | Loại khỏi scope |
| Hook từng tool call hoặc timer nền | Có thể giảm khoảng chưa lưu | Runtime-specific, thêm vận hành và authority | Không tự đưa vào; cần yêu cầu rõ và design riêng nếu cần |

Proceed với hai delta giới hạn. Pivot nếu safe snapshots không đủ yêu cầu recovery
thực tế; không thêm hook lén để tạo cảm giác “live”. Dừng progression khi có blocker
hoặc không thể kiểm chứng hành vi đã hứa.

## Domain research
| Topic | Source | Relevance | Confidence and limits |
|---|---|---|---|
| Cross-session continuity | Walkinglabs lecture 05 người dùng cung cấp; đã fetch/read trong phiên này | Persist progress, decision rationale, verification và repo baseline thay vì chỉ chat | Là design input; không lấy benchmark/model claims làm kết quả của kit |
| Existing restart boundaries | `.sdlc-kit/references/context.md` | Ghi safe boundaries và không tự commit; phiên mới check repository thực tế | Source nội bộ đã đọc; runtime enforcement chưa được chứng minh |
| Canonical state | `.sdlc-kit/contracts/runtime-state.md` | Context không được cấp acceptance riêng hoặc override approval | Validator kiểm tra dữ liệu, không thể buộc mọi agent tùy ý phải tuân thủ |

## PRFAQ applicability
Không tạo PRFAQ riêng: đây là hai delta developer-tool có người dùng/quyền và
scope đã rõ, không phải launch sản phẩm mới. Discovery/options và các phase sau
đủ home cho trade-off; không tăng số file mặc định.

## Scope and exclusions
Include tên mới cho aggregate, cập nhật active references/contracts/tests có liên
quan và cơ chế timestamp snapshot project-local với mandatory agent check-in.
Chỉ đọc newest của active scope; mở canonical dependency được trỏ tới khi cần.
Include xác minh selection, dữ liệu hỏng/thiếu/stale và interrupted persistence.

Exclude transcript recovery, unattended execution, auto-approval/commit/publish,
global config, tự rename smoke/history, đọc tất cả scope và sao chép kit từng phase.
Không cam kết interval timer khi user chưa yêu cầu rõ; discovery acceptance chỉ
chốt phạm vi, không tự chốt schema/CLI hoặc cơ chế migration.

## Risks and decisions
| Risk or decision | Consequence | Owner and frontier |
|---|---|---|
| New filename làm stale old scopes | Không rewrite approval để che migration | Design: chốt compatibility/opt-in migration trước code |
| Newest malformed hoặc timestamp collision | Chọn sai snapshot có thể lặp công việc | Design/test-design: deterministic ordering, atomicity, fail rõ, không fallback âm thầm |
| Summary sai hoặc repo đã đổi | Không được tin progress là fact đã verify | Design/verification: đối chiếu canonical state và relevant fingerprints |
| Agent không đọc instructions | Hướng dẫn không là runtime enforcement | Review: nêu rõ mức bảo đảm; không claim universal auto-resume |
| Crash trước lúc persist | Mất phần việc chưa ghi | User/design: giới hạn recovery vào saved checkpoint, không suy đoán completion |

## Decision
| Decision | Rationale | Reversal evidence | Owner |
|---|---|---|---|
| Proceed đề xuất, chờ native acceptance | Tên design hợp aggregate và timestamped newest-only đáp ứng phản hồi với scope nhỏ | Thiết kế/test cho thấy không thể giữ approval safety hoặc newest-only mà không tăng phạm vi đáng kể | User duyệt; parent orches; Terra code |

## Acceptance criteria
- Problems/options truy được về actual user input và source đã đọc.
- Snapshot naming dùng timestamp, không fixed latest; mặc định không đọc history.
- Existing approval và unrelated user work được bảo toàn.
- Remaining engineering decisions có owner/frontier và phải chốt trước code.
- Không gọi baseline tests là nghiệm thu feature hoặc coi user intake là Accept.
