# SDLC Kit

Harness workflow cho coding agent: đưa một thay đổi phần mềm đi qua đủ vòng đời —
đặc tả, thiết kế, triển khai bằng TDD, kiểm thử, review, ship — với tài liệu đầu ra
cố định, checkpoint duyệt từng phase và khả năng tiếp tục khi đổi session hoặc crash.
Chạy trên **Claude Code** và **OpenCode** với cùng một bộ quy trình.

## Giới thiệu

- **37 lệnh `/sdlc-*`:** 22 lệnh lẻ, 7 lệnh gộp theo giai đoạn, 8 lệnh theo tình huống
  (feature, hotfix, migrate, incident...).
- **Tài liệu đầu ra cố định:** feature 9 file, hotfix 3 file; validator kiểm tra nội
  dung chứ không chỉ kiểm tra tiêu đề.
- **Duyệt từng phase:** agent trình bày tài liệu, bạn Accept / Reject / Revise / Pause;
  phase sau chỉ chạy khi phase trước đã được duyệt và còn hợp lệ.
- **TDD theo vertical slice:** RED trước, minimal GREEN sau; code và test được ràng
  buộc bằng evidence (lệnh, log, hash), không bằng lời khẳng định.
- **Tiếp tục session:** snapshot tiến độ theo timestamp để session mới hoặc session
  vừa crash đọc lại, kèm hook tùy chọn cho Claude Code.
- **Không đụng vào dự án của bạn:** kit nằm trong `.sdlc-kit/`, không ghi đè agent,
  skill hay cấu hình hiện có.

## Cài đặt

Yêu cầu: Node.js 18+, Python 3.10+ (validator cần thêm PyYAML).

```bash
# Cài vào dự án, tự thiết lập khi cài (chạy tại root repo)
npm install --save-dev @hienvm6/sdlc-kit

# Hoặc không thêm dependency
npx @hienvm6/sdlc-kit                          # project hiện tại
npx @hienvm6/sdlc-kit --project /path/to/app   # project chỉ định
```

Hoặc từ GitHub:

```bash
git clone https://github.com/vhien2605/agent-setup.git
node agent-setup/.sdlc-kit/bin/sdlc-kit.mjs --project /path/to/app
```

Sau khi cài, mở lại project hoặc session để Claude Code / OpenCode nhận lệnh mới.
Installer không ghi đè file có sẵn; nếu tên đã tồn tại, nó dừng trước khi ghi.

## Cách dùng

```text
/sdlc-<command> <scope> [lightweight|standard|comprehensive] [focus]
```

`scope` là slug của thay đổi (ví dụ `payment-retry`) hoặc đường dẫn tài liệu có sẵn.
`profile` quyết định độ sâu, không bỏ checkpoint. Gọi lại cùng `scope` để tiếp tục:
agent đọc `.sdlc/state/<scope>.json` và chỉ bỏ qua phase còn hợp lệ.

**Chạy cả vòng đời cho một tính năng:**

```text
/sdlc-feature payment-retry standard
```

**Hoặc chạy từng giai đoạn:**

| Lệnh | Việc làm | Output |
|---|---|---|
| `/sdlc-setup` | Hiểu repo, ràng buộc, domain | Overview, constraints, glossary dùng chung |
| `/sdlc-spec` | Discovery, business, product | `01-discovery.md`, `02-prd.md` |
| `/sdlc-plan` | Thiết kế, epics, SRS, test case, kế hoạch | `03-design.md` … `07-impl-plan.md` |
| `/sdlc-build` | Triển khai từng slice theo TDD | Code, test, evidence |
| `/sdlc-test` | Chạy test/build/typecheck, traceability | `08-review.md` |
| `/sdlc-review` | Code review, security, performance | `08-review.md` |
| `/sdlc-ship` | Đồng bộ tài liệu, chuẩn bị release | `09-ship.md` |

**Theo tình huống:** `/sdlc-greenfield`, `/sdlc-feature`, `/sdlc-module`,
`/sdlc-enhance`, `/sdlc-hotfix`, `/sdlc-migrate`, `/sdlc-architecture-change`,
`/sdlc-incident`.

**Lệnh lẻ** (mỗi lệnh dừng sau phase của nó): `/sdlc-onboard`, `/sdlc-constraints`,
`/sdlc-discover`, `/sdlc-brd`, `/sdlc-prd`, `/sdlc-srs`, `/sdlc-domain`,
`/sdlc-architect`, `/sdlc-design`, `/sdlc-api-design`, `/sdlc-test-design`,
`/sdlc-tasks`, `/sdlc-implement`, `/sdlc-verify`, `/sdlc-code-review`,
`/sdlc-security`, `/sdlc-performance`, `/sdlc-debug`, `/sdlc-refactor`,
`/sdlc-complete`, `/sdlc-release`, `/sdlc-retro`.

### Tài liệu đầu ra

Feature nằm ở `docs/features/<scope>/`: `01-discovery`, `02-prd`, `03-design`,
`04-epics`, `05-srs`, `06-testcases`, `07-impl-plan`, `08-review`, `09-ship` (đều `.md`).
Hotfix nằm ở `docs/hotfixes/<scope>/`: `01-analysis`, `02-review`, `03-ship`.
Scope cũ dùng `03-adr.md` vẫn hợp lệ.

### Duyệt từng phase

Sau mỗi phase, agent hiển thị đường dẫn, hash và kết quả kiểm tra rồi hỏi bạn:
**Accept** (ghi nhận), **Reject** (giữ bản nháp, chặn phase sau), **Revise** (sửa và
trình lại) hoặc **Pause**. Hộp duyệt chỉ dùng cho tài liệu; code và test được kiểm
bằng evidence. Câu hỏi về lựa chọn kỹ thuật là câu hỏi riêng, không phải hộp duyệt.

### Tiếp tục khi đổi session hoặc crash

```bash
python3 .sdlc-kit/scripts/context.py save <scope> < summary.json   # lưu tiến độ
python3 .sdlc-kit/scripts/context.py read <scope>                  # đọc bản mới nhất
```

`read` trả `CURRENT`, `STALE` (kèm danh sách file đã đổi) hoặc `MISSING`. Snapshot
chỉ là ghi chú điều hướng, không thay thế approval; agent vẫn kiểm tra lại state.

Muốn Claude Code tự đọc khi mở session và nhắc lưu khi dừng, thêm vào
`.claude/settings.json` của project:

```json
{
  "hooks": {
    "SessionStart": [{"matcher": "startup|resume|clear|compact", "hooks": [
      {"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.sdlc-kit/scripts/context_hook.py"}]}],
    "Stop": [{"hooks": [
      {"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.sdlc-kit/scripts/context_hook.py"}]}]
  }
}
```

### Kiểm tra

```bash
python3 .sdlc-kit/scripts/validate.py --project . --state .sdlc/state/<scope>.json
```

Chi tiết quy trình: [`.sdlc-kit/workflows/README.md`](.sdlc-kit/workflows/README.md).
Nguồn tham khảo: [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
