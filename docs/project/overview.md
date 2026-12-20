---
id: artifact-naming-session-continuity:context
status: IN_REVIEW
scope: artifact-naming-session-continuity
dependencies: []
traceability: []
---
# Project context — naming và session continuity

## Purpose
Thiết lập baseline brownfield cho scope `artifact-naming-session-continuity`,
profile standard. Người dùng đã chọn “Chuẩn bị rồi triển khai”: duyệt prerequisite,
implement từng slice rồi kiểm thử/nghiệm thu. Đây là context chờ duyệt, không phải
TASK/design được chấp nhận hay quyền tự commit/publish.

## Repository evidence
| Fact | Actual path/version or source | Verified observation |
|---|---|---|
| Baseline | Git `bb3b4c8`, `package.json` | Local package `@hienvm6/sdlc-kit` 0.2.0; không suy ra trạng thái npm/GitHub từ version này |
| Runtime | `package.json`, `.sdlc-kit/bin/sdlc-kit.mjs` | Node >=18; CLI hiện chỉ setup project/init/help, chưa có lệnh resume/report progress |
| Python | `.sdlc-kit/scripts/install.py`, `.sdlc-kit/scripts/validate.py` | Installer và validator Python; môi trường đọc được Python 3.14.4, Node v22.22.1 |
| Output map | `.sdlc-kit/contracts/output-map.json` | Thứ tự hiện hành: discovery, PRD, **03-adr**, epics, SRS, testcases, impl-plan, review, ship |
| Nội dung design | `.sdlc-kit/templates/feature-architecture.md`, `README.md` | File aggregate chứa domain, kiến trúc, quyết định, LLD và interfaces; không chỉ ADR |
| Stories | `.sdlc-kit/contracts/output-map.json` | PR/US ở PRD; epic/story chia slice ở epics; cần giữ đúng home thay vì dồn tất cả vào design |
| Resume hiện có | `.sdlc-kit/workflows/README.md`, `.sdlc-kit/references/context.md` | Đã yêu cầu đọc state, rehash và giữ next task/verification; chưa có cơ chế live progress/crash recovery được kiểm chứng cho scope mới |
| Gate hiện có | `.sdlc-kit/scripts/validate.py`, `.sdlc-kit/contracts/runtime-state.md` | Validator read-only kiểm tra snapshots/approval/evidence; state không đồng nghĩa với agent tự chạy tiếp sau crash |
| Tests và typecheck | `package.json`, `tests/test_validation.py`, `tests/test_content_rules.py`, `tests/test_installation.py`, `pyproject.toml` | `npm test` và `mypy` là command candidates; kết quả baseline ghi riêng trong `.sdlc/evidence/` sau khi thực thi |
| CI | `.github/workflows/` | Không tìm thấy workflow bằng glob; không tuyên bố CI đã chạy |
| Working tree trước scope mới | `git status --short` | Có untracked `.sdlc/smoke/` và `docs/framework-design/haiku-run/`; bảo toàn, không rename hàng loạt vào đây |
| State cũ | `.sdlc/state/framework-adjustments.json` | Là record Revise chính sách cũ, không phải accepted TASK/TC/design cho scope mới |

## Scope and boundaries
Hai delta được chọn qua native question:

1. Đổi canonical aggregate `03-adr.md` thành `03-design.md`; cập nhật map,
   templates/guidance/validator/test và các liên kết active tương ứng. Chưa
   quyết định cơ chế migrate các project cũ; không tự rename lịch sử/approval.
2. Context live project-local trong **`.sdlc/context/<scope>/`**, tách khỏi
   `docs/`: tiến độ, quyết định và lý do, verification, blockers, next step.
   Theo phản hồi trực tiếp của người dùng tại checkpoint onboarding, hướng dẫn
   agent phải bắt buộc check **bản latest của scope hiện tại** trong folder này
   mỗi khi bắt đầu/tiếp tục công việc, không đọc toàn bộ lịch sử hoặc scope khác.
   Latest cần chứa phase/task hiện tại, tiến độ, blocker, bước tiếp theo và
   pointer tới quyết định/evidence/approval liên quan. Chỉ mở thêm tài liệu được
   trỏ tới khi cần thực hiện bước hiện tại hoặc kiểm tra tính hợp lệ; không
   quét/replay toàn bộ journal. Đối chiếu repo/hash và acceptance cần thiết trước
   khi hành động; cập nhật latest tại các mốc an toàn. Nếu latest thiếu/hỏng/stale,
   báo rõ và phục hồi có giới hạn, không âm thầm đọc tất cả hoặc tự suy ra approval.
   Không chỉ chờ lúc kết thúc session vì crash có thể đến trước đó.
   Không thêm file numbered thứ mười; không nhân bản spec/approval vào context.

Người dùng quyết định scope và nghiệm thu; agent soạn, thực thi và báo evidence.
Không cài thêm kit/dependency, không thay provider/agent configuration, không tự
commit/push/publish hoặc sửa smoke đang paused. Không hứa khôi phục transcript
hay thao tác chưa được ghi trước crash.

Tham khảo người dùng cung cấp:
https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md
Đã đọc lecture: persisted progress, decision rationale, verification và repo
baseline giúp rebuild; đây là design input, không phải evidence hiệu quả của kit.
Ví dụ commit tự động trong bài không mở rộng quyền vận hành ở repo này.

## Known unknowns
| Question | Impact | Owner | Answer/source or blocking status |
|---|---|---|---|
| Migration file cũ: chỉ cảnh báo hay hỗ trợ chuyển tên có kiểm soát? | Có thể làm stale approvals hoặc ghi đè file mới | User/design | Chốt trước architecture; chưa có quyền di chuyển project cũ |
| “Live” cập nhật ở safe boundary hay cần runtime hook theo sự kiện? | Tính khả thi khi kill/crash giữa thao tác; cross-runtime support | User/design | Phải chốt trước code; không mặc định thêm hook/scheduler |
| Resume CLI và schema journal/progress cụ thể? | Atomicity, stale data và concurrency | Design/test-design | Đề xuất sau discovery; cần test interrupted write và repo drift |
| Xác thực OpenCode/Claude end-to-end hiện tại? | Mức assurance nghiệm thu integration | Verification | Chưa chạy lại; test thư viện không chứng minh session thật tự resume |

## Acceptance criteria
- Context phân biệt baseline quan sát được, ý định đã chốt và quyết định còn mở.
- Locate được output map, CLI, validator, tests và state; không dùng summary cũ
  thay cho source hiện tại.
- Không ghi nhận implementation, migration, browser/runtime integration hay
  acceptance chưa xảy ra.
- Các unknown có owner/frontier và chặn phase phụ thuộc khi chưa giải quyết.
