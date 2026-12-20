---
id: artifact-naming-session-continuity:constraints
status: IN_REVIEW
scope: artifact-naming-session-continuity
dependencies: [artifact-naming-session-continuity:context]
traceability: []
---
# Engineering constraints — naming và continuity

## Purpose
Ràng buộc scope `artifact-naming-session-continuity` theo context đã được Accept
tại `docs/project/overview.md`. Đây là floor cho thay đổi framework, không cấp
quyền migrate các sandbox cũ, commit, publish hoặc triển khai.

## Constraints and quality floor
| Constraint | Rationale/source | Measurable floor | Owner |
|---|---|---|---|
| Latest-only startup | Yêu cầu trực tiếp của người dùng | Mặc định chỉ đọc latest của scope hiện tại; không enumerate/replay history hoặc scope khác; mở dependency liên quan khi cần | Design/test-design |
| Canonical home | Context đã duyệt | Session progress ở `.sdlc/context/<scope>/`, không ở `docs/`; giữ chín feature Markdown, ba hotfix Markdown | Framework maintainer |
| Authority | Governance và runtime contract | Không tự Accept, commit, push, install, publish hoặc resume phase chưa đủ prerequisite | Agent/user |
| Crash honesty | Process có thể chết trước khi ghi | Chỉ phục hồi checkpoint đã ghi bền; incomplete/stale state phải được phát hiện, không suy ra thao tác đã thành công | Design/verification |
| Consistency | State và progress có mục đích khác nhau | Approval/evidence canonical không nhân bản thành nguồn quyền trong latest; resume revalidate snapshot cần thiết | Design/security |
| File safety | Existing project/user work | Không ghi đè file đích, không rename lịch sử/approval tự động; migration strategy phải được duyệt trước code | Design/user |
| Compatibility | `package.json`, CLI hiện hành | Giữ setup/init không ghi đè và Node >=18; dùng Python 3.10+ theo help hiện tại; không thêm dependency nếu chưa có quyền | Implementation/review |
| Regression floor | Baseline 73 tests chạy trong onboarding | Toàn bộ suite đang có tiếp tục PASS; không skip/xóa assertion để đạt GREEN; test count không thay thế behavioral coverage | Implementation/verification |
| Gate floor | `.sdlc-kit/gates/phase-gate.md` | Mỗi phase có native checkpoint đúng hash; thiếu approval vẫn BLOCKED; FAIL không được waive | Agent/user |
| Packaging | `package.json` file allowlist | Runtime cần thiết được ship; state/context/approval/evidence/tests/smoke không vào npm payload | Implementation/verification |
| Redaction | Progress có thể được chia sẻ | Không lưu credentials/token hoặc full chat; chỉ tóm tắt cần thiết và pointer có giới hạn | Agent/review |

Không đặt latency SLA hoặc phần trăm coverage tùy ý. Đo timing/read scope tại
test-design; kiểm soát latest-only bằng hành vi đọc, không chỉ bằng số millisecond
trên máy hiện tại. Baseline log: `.sdlc/evidence/artifact-naming-session-continuity/`.

## Commands and negative controls
| Trusted project command | Required scope | Actual control/evidence path | Failure behavior |
|---|---|---|---|
| `npm test` | Toàn bộ suite theo package.json | `baseline-tests.log`: 73 tests PASS ở onboarding | Nonzero chặn implementation/verification; không giảm bar |
| `python3 .sdlc-kit/scripts/validate.py --framework` | Catalog, adapters, skills và provenance | `framework.log`: PASS ở onboarding | Nonzero chặn acceptance của thay đổi runtime |
| `python3 -m unittest discover -s tests -p test_validation.py -q` | Existing public validator fixtures | `constraints-controls.log`: positive/missing-or-stale approval/malformed-state controls | Test thất bại chặn claim gate enforcement |
| `mypy` với `pyproject.toml` | Python runtime scripts | Khi implementation sửa Python phải thực thi; hiện NOT_RUN trong scope này | Tool không có là BLOCKED cho check bắt buộc, không gọi PASS |
| `npm pack --dry-run --json` | Package inclusion/exclusion | Chạy trong verification của snapshot đã implement; hiện NOT_RUN | Payload chứa context/history hoặc thiếu runtime mới là FAIL |

Các command trên lấy từ cấu hình và test suite đã đọc; log metadata không phải
lệnh để tự động thực thi. Existing validator controls không chứng minh continuity
mới: test interrupted write, latest-only read, drift và naming sẽ được thiết kế
rồi duyệt seam trước khi viết test RED.

## Conflicts and exceptions
- Latest-only tối ưu startup nhưng không bỏ qua prerequisite/hash verification.
  Latest là navigation summary, không phải nguồn approval thay `.sdlc/state/`.
- Migration có thể làm stale acceptance: không “sửa” hash lịch sử cho hợp tên mới.
  Chính sách chuyển tên và recovery còn thuộc design, không được đoán lúc code.
- “Live” không đồng nghĩa background daemon hoặc hook theo từng tool call.
  Chỉ chọn cơ chế sau checkpoint design và không sửa agent/provider config ngoài quyền.
- CI, chạy session thật và crash thật chưa được chứng minh; unit/subprocess
  tests không được gắn nhãn runtime end-to-end nếu không thực thi tương ứng.
- Không có exception đang được cấp. Mọi đề xuất hạ floor phải hỏi riêng, có owner,
  lý do và thời hạn; không waive mandatory acceptance hoặc failing tests.

## Acceptance criteria
- Floor truy được về context/user input và command thực tế; unknown không bị đổi
  thành promise enforcement.
- Existing validator có control dương/âm/error được chạy ở fixture cô lập.
- Test mới phải độc lập với implementation, có RED đúng nguyên nhân và GREEN thật.
- Latest-only được kiểm tra bằng read boundaries; không bắt agent đọc tất cả history.
- Không tiến hành implementation khi chưa có accepted design/TC/TASK.
