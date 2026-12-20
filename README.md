# SDLC Workflow Kit

Bộ workflow đưa thay đổi phần mềm từ lúc xác định nhu cầu đến thiết kế, triển khai,
kiểm thử, review và chuẩn bị release. Có thể dùng lệnh riêng cho từng công việc
hoặc chọn flow gộp theo loại dự án/thay đổi. OpenCode và Claude Code dùng chung
quy trình, checkpoint và cấu trúc đầu ra.

**Giữ nguyên** agent, skill Java/brainstorming và provider/permission hiện có.
Các lệnh mới dùng namespace `/sdlc-*`; procedure nội bộ dùng `sdlc-core-*`.

## Cài đặt

### Qua npm

**`0.3.0` bổ sung home mới `03-design.md` (legacy `03-adr.md` vẫn hợp lệ), lệnh `context save|read` để tiếp tục session sau crash và question budget cho agent. `0.2.0` bổ sung cổng chất lượng nội dung chặt hơn và đổi thứ tự output theo VSAF**
(`03-adr` → `04-epics` → `05-srs`, trước đây `03-srs` → `04-adr` → `05-epics`).
Default mới là `03-design`; scope cũ giữ canonical path đã ghi, không tự đổi tên
hoặc rewrite approval. Chỉ dùng lệnh npm dưới đây khi phiên bản đã được duyệt trên
registry; trạng thái phát hành phải được xác minh riêng.
Nâng dependency npm không tự ghi đè kit/settings đã cài ở project; installer vẫn
giữ nguyên bản hiện có. Không xem cập nhật package là đã migrate contract/output.

**Cài một lần, tự thiết lập ngay** tại root repository code đang làm:

```bash
npm install --save-dev @hienvm6/sdlc-kit@0.4.0
```

`postinstall` tạo `.sdlc-kit/` và các entry point native; không cần chạy `init`.
Settings đã có sẽ được giữ nguyên, không tự upgrade hoặc ghi đè.

**Không muốn thêm dependency vào dự án:** dùng một lệnh:

```bash
npx @hienvm6/sdlc-kit@0.4.0
```

Hoặc chỉ định repository đích:

```bash
npx @hienvm6/sdlc-kit@0.4.0 --project /path/to/my-app
```

Cần Node.js 18+ và Python 3.10+; validator cần thêm PyYAML trong môi trường Python
đang sử dụng. Installer không tự cài dependency hay thay đổi cấu hình global.
Npm install chỉ tự thiết lập khi lifecycle scripts được cho phép. Nếu dùng
`--ignore-scripts` hoặc package manager chặn scripts, dùng lệnh `npx` phía trên.
Global install không tự thiết lập project. `init` vẫn là alias tương thích cũ.

### Context snapshot (tiếp tục session sau khi chuyển hoặc crash)

Lưu JSON summary qua stdin và đọc snapshot mới nhất (trong project đã cài kit: `python3 .sdlc-kit/scripts/context.py save|read <scope>`):

```bash
node .sdlc-kit/bin/sdlc-kit.mjs context save <scope> --project <project> < summary.json
node .sdlc-kit/bin/sdlc-kit.mjs context read <scope> --project <project>
```

`scope` phải được chỉ định rõ. Snapshot chỉ là navigation, không phải approval;
`CURRENT` không thay thế canonical validation. `STALE` trả exit 3 và không trả
summary; lỗi đầu vào hoặc I/O trả JSON trên stderr. Không đưa secrets hoặc full
chat vào summary. Agent đọc snapshot khi bắt đầu/tiếp tục và lưu tại các safe boundary theo
`.sdlc-kit/workflows/README.md` (mục Session continuity); thiếu context thì khám phá canonical có giới hạn.

#### Hook tự động (tùy chọn, Claude Code)

Installer không ghi settings của bạn. Muốn session tự đọc context khi mở/tiếp tục và
được nhắc lưu khi dừng, thêm vào `.claude/settings.json` của project:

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

`SessionStart` chèn snapshot mới nhất làm navigation (CURRENT/STALE/MISSING); `Stop`
chỉ nhắc lưu một lần khi `.sdlc/state/<scope>.json` đổi sau snapshot cuối. Hook chỉ đọc,
không approve, không bao giờ làm hỏng session; không có timer hay hook từng tool call.
Muốn tắt, xóa hai mục trên.

### Qua GitHub — không cần chờ npm

Clone framework ra ngoài repository code, rồi chạy installer:

```bash
git clone https://github.com/vhien2605/agent-setup.git
node agent-setup/.sdlc-kit/bin/sdlc-kit.mjs --project /path/to/my-app
```

Không cần copy thư mục thủ công. Mở lại project/session OpenCode hoặc Claude Code
để runtime nhận các command mới.

**Trạng thái kiểm thử:** tarball npm và cài đặt/validator đã được kiểm thử.
Chưa xác nhận discovery OpenCode
trong project mới bằng probe API; flow tương tác end-to-end chưa được kiểm thử.
Không xem kiểm tra cấu trúc PASS là bằng chứng agent đã chạy thành công toàn bộ flow.

### Tách framework khỏi dự án thật

```text
my-app/
├── src/                    # Code của dự án
├── .sdlc-kit/              # Workflow, contracts, templates, references, validator
├── .claude/skills/sdlc-*/   # Entry points mỏng
└── .opencode/commands/     # Entry points mỏng
```

- Installer không tạo `docs/`, `sdlc/` hay `bin/` tại root dự án; không tạo state
  `.sdlc/` trước khi chạy flow.
- Không chép tài liệu nghiên cứu/phát triển, tests, approvals hoặc evidence của
  framework sang dự án hay vào npm package.
- Không ghi đè `AGENTS.md`, `CLAUDE.md`, agent, skill hay cấu hình hiện có.
- Nếu tên skill/command hoặc `.sdlc-kit/` đã tồn tại, installer dừng trước khi ghi.
  Bản đầu chưa hỗ trợ update/uninstall tự động; không xóa bản cũ khi chưa kiểm tra.
- `.sdlc/` và tài liệu dự án chỉ sinh khi thực sự chạy flow. Agent không được ghi
  code hoặc output của dự án vào `.sdlc-kit/`.

Cấu trúc runtime này dùng thống nhất trong repository framework và npm package:
`.sdlc-kit/`, `.claude/`, `.opencode/`. Chỉ README, metadata package và giấy phép
nằm ngoài các thư mục ẩn. Tài liệu phát triển framework không được đưa vào npm.

Tên thư mục có dấu `.` không tự ngăn Git track. Nếu dự án muốn giữ tooling cục bộ,
hãy chủ động cấu hình `.gitignore` theo chính sách của dự án; installer không tự
ẩn thay đổi khỏi Git hoặc sửa `.gitignore` hiện có.

## Cách gọi lệnh

Chọn **một lệnh phù hợp** với việc cần làm; các ví dụ không phải danh sách lệnh cần
chạy nối tiếp.

Cú pháp chung:

```text
/sdlc-<command> <scope-or-artifact-path> [profile] [focus]
```

- `scope`: slug ổn định, ví dụ `payment-retry`; hoặc đường dẫn artifact hiện có.
- `profile`: `lightweight`, `standard`, `comprehensive`. Khác nhau về độ sâu, **không**
  giảm số checkpoint hay bỏ quality gate. Mặc định standard; greenfield dùng
  comprehensive, hotfix/incident dùng lightweight.
- `focus`: giới hạn trọng tâm, ví dụ `authorization` hoặc `TASK-003`.
- Thiếu scope/quyết định quan trọng: agent hỏi bằng native question trước khi ghi.
  Thiếu tool hỏi hoặc chưa có phản hồi: BLOCKED, không tự chấp thuận.

Ví dụ lựa chọn:

| Việc cần làm | Lệnh gợi ý |
|---|---|
| Thêm tính năng vào sản phẩm hiện có | `/sdlc-feature payment-retry standard` |
| Sửa lỗi khẩn cấp | `/sdlc-hotfix null-order lightweight` |
| Khởi tạo dự án mới | `/sdlc-greenfield order-service comprehensive` |

OpenCode đọc `.opencode/commands/sdlc-*.md`; Claude Code đọc entry points trong
`.claude/skills/sdlc-*`. Cả hai đọc procedure từ `.sdlc-kit/`.
Nếu vừa thêm pack vào một runtime đang mở, mở lại project/session hoặc reload theo
runtime để cập nhật discovery. Không cần chép skill ra cấu hình global.

21 engineering core skills + governance dùng portable Agent Skills metadata.
37 public Claude entry points có thêm native `disable-model-invocation` và
`argument-hint` để giữ user-only invocation; strict portable validator có thể từ
chối các extension này. Native discovery và portable-core compliance là hai phép
kiểm riêng; không tuyên bố toàn bộ 59 skill cùng đạt strict portable schema.

## Output mặc định: đúng 9 file feature, 3 file hotfix

Một lifecycle feature hoàn chỉnh dùng `docs/features/<scope>/`:

Scope cũ giữ canonical `03-adr.md` đã ghi và approval lịch sử; không tự rename.

| File | Nội dung canonical |
|---|---|
| `01-discovery.md` | Vấn đề, stakeholders, scope, non-goals, quyết định |
| `02-prd.md` | Business/BRD sections, BR, mục tiêu; PRD, PR và US |
| `03-design.md` | Domain delta, kiến trúc/ADR, LLD, interface, ERD/sequence nếu cần; chốt mọi tên route/field/cookie/mã trạng thái và seam kiểm thử |
| `04-epics.md` | Nhóm outcome/epic và liên kết các slice, phủ PR/US; không nhân đôi TASK |
| `05-srs.md` | FR/NFR/EC/UC, tiêu chí chấp nhận; suy ra từ PRD, ADR và epics, dùng lại nguyên văn tên của ADR |
| `06-testcases.md` | Test strategy, seams, TC và coverage |
| `07-impl-plan.md` | TASK/dependencies, implementation, TDD RED/GREEN và evidence |
| `08-review.md` | Verification report, traceability, Spec/Standards, security/performance |
| `09-ship.md` | Completion/handoff, readiness, migration/deploy/rollback plan |

Thứ tự mặc định theo lifecycle: `/sdlc-spec` phụ trách `01–03`, `/sdlc-plan`
phụ trách `04–07`, review/ship phụ trách `08–09`. Plan có thể bổ sung vào SRS và
xin duyệt lại khi nội dung thay đổi. Với scope đã có tài liệu, giữ nguyên đường
dẫn canonical và ID đã được duyệt; không tự đổi tên file hoặc sửa lịch sử approval.

Hotfix dùng `docs/hotfixes/<scope>/`:

| File | Nội dung canonical |
|---|---|
| `01-analysis.md` | Reproduction/root cause, delta spec/design, TC, TASK, fix/TDD evidence |
| `02-review.md` | Regression/verification, traceability và review chuyên môn |
| `03-ship.md` | Completion/handoff, readiness và rollback |

Không sinh mặc định `10-completion.md`, test-report riêng, `implementation.json`,
`traceability.json`, BRD/LLD riêng hay report riêng cho từng reviewer.
Completion cập nhật shared `KNOWLEDGE.md`, `GLOSSARY.md` và context nếu bị ảnh hưởng.
Metadata state/approval/evidence lưu nhẹ trong `.sdlc/`, không thêm Markdown feature.
Executable API/schema contracts hoặc diagram source riêng **chỉ** thêm khi thực sự
cần; mặc định ưu tiên section/diagram inline.

Lệnh lẻ chỉ tạo/cập nhật file liên quan, không tạo ngay chín file trống. Cùng một
document được cập nhật qua nhiều phase; mỗi phiên bản đổi cần duyệt lại.
Mapping máy đọc: [`.sdlc-kit/contracts/output-map.json`](.sdlc-kit/contracts/output-map.json).

## Ràng buộc nội dung output

Đủ tên file/heading **không** có nghĩa tài liệu đạt yêu cầu:

- **Discovery/PRD:** phải có nguồn và clarification thực tế, phương án/decision,
  mục tiêu đo được, story có acceptance criteria, validation và impact.
- **SRS:** đúng thứ tự chương **0–11** (control → introduction → context → overview
  → data → FR → state → rules → NFR → constraints/interfaces → RTM → appendix);
  từng FR có actor, inputs, pre/post-condition, luồng chính/lỗi và oracle;
  từng NFR có môi trường, metric, threshold và cách đánh giá. Có data/state/rule
  model, interface/auth/error guarantees, impact và RTM.
- **Discovery** còn phải có Domain research, PRFAQ applicability và Decision
  (Proceed/Pivot/Kill) kèm bằng chứng đảo ngược; **PRD** có Blast radius.
- **ADR/Epics** (viết trước SRS): quyết định có alternatives/rationale/consequences
  và Grill basis; boundaries, readiness/risk; seam kiểm thử; epic/story phủ PR/US,
  có acceptance và file ownership (chỉ đường dẫn mã nguồn).
- **SRS** có mục Edge cases (EC) và cấm từ mơ hồ `should/might/optionally`.
- **TC/Plan:** case có dữ liệu, bước, expected result và oracle độc lập; task có
  FR/NFR/TC, paths, dependencies và done criterion. Không ghi RED/GREEN trước khi chạy.
- **Review/Ship:** kết quả thật với command/log/hash, traceability, severity
  (MUST FIX/SHOULD FIX/NOTED), quality gate, impact; ship có PR và merge strategy;
  phân biệt readiness với quyền commit/push/deploy và trạng thái đã thực hiện.

**Nhất quán giữa các file:** mỗi file là nguồn của phần nó sở hữu; file sau dùng lại
nguyên văn tên của file trước. Validator báo `dangling-identifier` nếu ID được trích
mà file sở hữu không định nghĩa; khớp tên/route/mã kiểm bằng criterion semantic.
Lỗi ở file trước là yêu cầu reopen phase sở hữu, không tự lách. Độ chi tiết tỷ lệ với
rủi ro (một bản ghi cho một hành vi quan sát được), không padding.

Validator kiểm tra section có nội dung, bảng có hàng dữ liệu, record có đủ trường,
đúng contract của file và review theo từng criterion với lý do/section cụ thể.
Review còn ràng buộc hash của contract/policy; đổi chuẩn nội dung làm review cũ
hết hiệu lực dù chưa sửa bytes của tài liệu.
Nó không chứng minh văn bản đúng về nghiệp vụ: vẫn cần review thật và native Accept.
Không dùng số từ/số dòng làm thước đo; không chấp nhận blanket `PASS: reviewed`.

Chi tiết: [content policy](.sdlc-kit/contracts/content-quality.md) và
[content rules](.sdlc-kit/contracts/content-rules.json).
Một bản domain nháp không phải ADR hoàn chỉnh; giữ rõ phase/frontier hiện tại.
Khi nâng chuẩn hoặc sửa nội dung, không tự chuyển approval cũ sang bản mới.

Framework cài **một lần tại root làm việc**, các phase đọc lại cùng bộ đó.
Với app nằm dưới một workspace đã có kit, validator có thể dùng thư viện chung:

```bash
python3 /workspace/.sdlc-kit/scripts/validate.py \
  --project /workspace/my-app --framework-root /workspace \
  --state .sdlc/state/my-feature.json
```

Không cài npm hoặc copy kit thêm vào từng feature/thư mục tài liệu.

## Lệnh gộp lifecycle — 7 lệnh

Cột **Ghép từ lệnh lẻ** cho biết atomic commands tương ứng với các phase trong
lifecycle. Đây là bản đồ thành phần để dễ hiểu flow; khi gọi lifecycle, không cần tự
chạy các lệnh lẻ thành phần. Lifecycle thực thi phase trực tiếp, mỗi phase có
checkpoint riêng. Trong bảng dưới, tên file trần là file feature phía trên; hotfix
dùng section tương ứng trong bộ ba file của nó.

| Lệnh gộp | Ghép từ lệnh lẻ (atomic) | Flow | Output |
|---|---|---|---|
| `/sdlc-setup` | `/sdlc-onboard` → `/sdlc-constraints` → `/sdlc-domain` | onboarding → constraints → domain baseline | Shared overview/context, constraints và glossary; không tạo thêm numbered feature doc |
| `/sdlc-spec` | `/sdlc-discover` → `/sdlc-brd` → `/sdlc-prd` | discovery → business → product | `01-discovery.md` → `02-prd.md` |
| `/sdlc-plan` | `/sdlc-domain` → `/sdlc-architect` → `/sdlc-srs` → `/sdlc-design` → `/sdlc-api-design` nếu cần → `/sdlc-test-design` → `/sdlc-tasks` | domain → architecture → requirements → design → interfaces nếu cần → test-design → planning | `03-design.md` + `04-epics.md` → `05-srs.md` → `06-testcases.md` → `07-impl-plan.md`; theo thứ tự VSAF: SRS suy ra từ PRD, ADR và epics |
| `/sdlc-build` | `/sdlc-implement` lặp cho từng vertical slice | implementation lặp theo vertical slice | Code/tests/migrations thực tế; TASK/TDD/evidence trong `07-impl-plan.md` |
| `/sdlc-test` | `/sdlc-verify` | Chỉ verification | Results/traceability trong `08-review.md`; không tự sửa code |
| `/sdlc-review` | `/sdlc-code-review` → `/sdlc-security` → `/sdlc-performance` (theo rủi ro) | code-review → security → performance, độ sâu theo rủi ro | Các section trong `08-review.md`; checkpoint từng phase |
| `/sdlc-ship` | `/sdlc-complete` → `/sdlc-release` | completion → release readiness | Shared knowledge/context updates và `09-ship.md`; không tự deploy |

Ví dụ chạy từng stage:

```text
/sdlc-setup payment-retry standard
/sdlc-spec payment-retry standard
/sdlc-plan payment-retry standard
/sdlc-build payment-retry standard TASK-001
/sdlc-test payment-retry standard
/sdlc-review payment-retry standard
/sdlc-ship payment-retry standard
```

Nếu thiếu prerequisite đã được duyệt, agent dừng để bổ sung; thứ tự câu lệnh
không thay thế validation. SRS phụ thuộc quyết định kiến trúc thì có preliminary
architecture checkpoint; plan phát hiện mâu thuẫn thì reopen SRS, không ép waterfall.

## Lệnh scenario — 8 lệnh

Cột **Ghép từ** cho biết lifecycle/atomic commands tương ứng với các phase trong
scenario. Đây là bản đồ thành phần để dễ hiểu flow; khi gọi scenario, không cần tự
chạy các lệnh thành phần. Scenario thực thi phase trực tiếp và vẫn có checkpoint
riêng cho từng phase.

| Lệnh | Ghép từ lifecycle/atomic commands | Trọng tâm bổ sung | Profile | Output tương ứng |
|---|---|---|---|---|
| `/sdlc-greenfield` | `/sdlc-setup` → `/sdlc-spec` → `/sdlc-plan` → `/sdlc-build` → `/sdlc-test` → `/sdlc-review` → `/sdlc-ship` | Khởi tạo baseline dự án | comprehensive | 9 feature files + shared baseline thực sự cần cập nhật |
| `/sdlc-feature` | `/sdlc-spec` → `/sdlc-plan` → `/sdlc-build` → `/sdlc-test` → `/sdlc-review` → `/sdlc-ship` | Kiểm tra và liên kết baseline hiện có | standard | 9 feature files; baseline được link, không nhân đôi |
| `/sdlc-module` | Feature flow: `/sdlc-spec` → `/sdlc-plan` → `/sdlc-build` → `/sdlc-test` → `/sdlc-review` → `/sdlc-ship` | Làm rõ ownership module và interface boundary | standard | 9 feature files; boundary/contract sections trong `03-design.md`/`05-srs.md` |
| `/sdlc-enhance` | `/sdlc-debug` → `/sdlc-srs` + `/sdlc-design` → `/sdlc-test-design` → `/sdlc-tasks` → `/sdlc-build` → `/sdlc-test` → `/sdlc-review` → `/sdlc-ship` | Delta requirements/design dựa trên impact | standard | Cập nhật 9-file feature set; không thêm impact report mặc định |
| `/sdlc-hotfix` | `/sdlc-debug` → `/sdlc-srs` → `/sdlc-test-design` → `/sdlc-tasks` → `/sdlc-build` → `/sdlc-test` → `/sdlc-review` → `/sdlc-ship` | Reproduction, root cause và regression tối thiểu | lightweight | Đúng bộ 3 hotfix files |
| `/sdlc-migrate` | `/sdlc-debug` → `/sdlc-architect` → `/sdlc-design` → `/sdlc-test-design` → `/sdlc-tasks` → `/sdlc-build` → `/sdlc-test` → `/sdlc-review` → `/sdlc-ship` | Rehearsal, compatibility và rollback | standard | 9 feature files; migration/TDD trong `07-impl-plan.md`, rollback trong `09-ship.md` |
| `/sdlc-architecture-change` | `/sdlc-debug` → `/sdlc-architect` + `/sdlc-domain` + `/sdlc-srs` → `/sdlc-design` → `/sdlc-test-design` → `/sdlc-tasks` → `/sdlc-build` → `/sdlc-test` → `/sdlc-review` → `/sdlc-ship` | Đánh giá ảnh hưởng và lưu lịch sử ADR | standard | 9 feature files; giữ ADR supersession/history |
| `/sdlc-incident` | `/sdlc-debug` → `/sdlc-design` → `/sdlc-tasks` → `/sdlc-retro` | Điều tra, đề xuất containment và remediation; không tự thực thi containment | lightweight | Các section analysis/plan/review trong bộ feature mặc định; không tạo incident report riêng, không tự containment/deploy |

Scenario gọi canonical phases trực tiếp. “Build” ở đây là TDD từng slice có
checkpoint, “ship” là readiness trừ khi có ủy quyền deploy riêng.
Incident chỉ tạo/cập nhật tài liệu liên quan, không giả tạo code/release để đủ file.

## Lệnh lẻ atomic — 22 lệnh

Mỗi lệnh dừng sau phase của nó và chỉ gợi ý bước kế tiếp. Lệnh refactor có safety
envelope riêng: checkpoint investigation/proposal/tests trước thay đổi, rồi
verification/review sau thay đổi; tái dùng phase canonical thay vì chép procedure.

| Lệnh | Trách nhiệm | Output/file hoặc section |
|---|---|---|
| `/sdlc-onboard` | Hiểu repo, stack, evidence và unknowns | Existing shared overview/context |
| `/sdlc-constraints` | Constraints, standards, quality floor | Existing constraints/policy và evidence `.sdlc` |
| `/sdlc-discover` | Problem, scope, stakeholders | `01-discovery.md` |
| `/sdlc-brd` | Mục tiêu đo được, BR/business rules | Business sections trong `02-prd.md` |
| `/sdlc-prd` | Product requirements, PR/US | Product sections trong `02-prd.md` |
| `/sdlc-srs` | FR/NFR/UC và measurable criteria | `05-srs.md` |
| `/sdlc-domain` | Language, invariants, bounded contexts | Shared `GLOSSARY.md`, domain delta trong `03-design.md` |
| `/sdlc-architect` | Architecture, alternatives, ADR | `03-design.md` |
| `/sdlc-design` | LLD, data, interactions, failure modes | Sections trong `03-design.md` hoặc `05-srs.md` |
| `/sdlc-api-design` | API/event/module guarantees | Interface sections `03-design.md`/`05-srs.md`; executable contracts chỉ khi cần |
| `/sdlc-test-design` | Strategy, seams, TC/coverage | `06-testcases.md` |
| `/sdlc-tasks` | Vertical slices, TASK, dependencies | `04-epics.md` + `07-impl-plan.md` |
| `/sdlc-implement` | Một slice RED → minimal GREEN | Code/tests thực tế + evidence trong `07-impl-plan.md` |
| `/sdlc-verify` | Chạy test/build/typecheck và traceability | Verification/traceability trong `08-review.md` |
| `/sdlc-code-review` | Fixed diff, Spec/Standards riêng | Sections trong `08-review.md` |
| `/sdlc-security` | Threats, findings, remediation evidence | Security section trong `08-review.md` |
| `/sdlc-performance` | Workload, baseline, measurements | Performance section trong `08-review.md` |
| `/sdlc-debug` | Repro, hypotheses, root cause/confidence | Analysis sections trong `03-design.md` hoặc hotfix `01-analysis.md` |
| `/sdlc-refactor` | Approved seam, behavior-preserving change | `03-design.md`, TC/plan/review sections và code/tests liên quan |
| `/sdlc-complete` | Đồng bộ docs/domain/knowledge | Shared knowledge/glossary/context + completion section `09-ship.md` |
| `/sdlc-release` | Readiness, deployment/rollback plan | `09-ship.md`; không có deploy authorization ngầm |
| `/sdlc-retro` | Lessons, owner và follow-up measure | Retrospective sections trong `08-review.md` |

Ví dụ lẻ và resume:

```text
/sdlc-srs docs/features/payment-retry/05-srs.md standard errors
/sdlc-test-design payment-retry standard
/sdlc-implement payment-retry standard TASK-002
/sdlc-feature payment-retry standard
```

Gọi lại cùng scope để resume: agent đọc `.sdlc/state/<scope>.json`, rehash artifacts
và dependencies rồi chỉ skip phase hoàn thành còn hợp lệ. State hỏng, thiếu
approval hoặc dependency đã đổi sẽ chặn/reopen phase liên quan; chat history không
phải nguồn approval duy nhất.

## Checkpoint, evidence và giới hạn

Sau **mỗi phase**, agent trình bày paths/hashes, summary, decisions, assumptions,
risks và kết quả structural/semantic/evidence, rồi hỏi bằng native question.
Chọn Accept / Reject / Revise / Pause; Review là đọc/giải thích trước khi hỏi lại,
không ép runtime nhận năm lựa chọn nếu tool chỉ hỗ trợ bốn:

- **Accept:** rehash rồi ghi actual response cho đúng artifact set/dependency
  snapshot; chỉ tiến khi gate PASS. Accept không override test FAIL.
- **Reject:** giữ draft/history, chặn dependents; hỏi reconsider/regenerate/stop.
- **Revise:** lấy feedback, sửa, validate và xin duyệt phiên bản mới.
- **Review:** đọc artifact theo yêu cầu rồi hỏi lại; không phải approval.
- **Pause/tool failure/cancel/không trả lời:** giữ state, không tự Accept.

Một file được nhiều phase cập nhật vẫn có một stable artifact ID. Không tạo
self-dependency hoặc alias/cycle giữa các phiên bản; lưu hash cũ trong approval
history, revalidate kết luận bị ảnh hưởng rồi xin duyệt bytes hiện tại. Acceptance
effective lấy từ state; không sửa YAML thành ACCEPTED sau khi đã hash.
Approval ghi canonical `phase`; state `phase_artifacts` phân biệt output hiện tại
với prerequisite. File không đổi nhưng sang phase mới vẫn cần checkpoint mới.

Engineering policy: public behavioral seams, independent expected values và
**RED → minimal GREEN** từng vertical slice; refactoring là activity review/refactor
riêng có chạy lại tests. Không suy diễn PASS từ code. Ghi command/log/exit/hash
thực tế; NOT_RUN không phải gate success.

Validator chỉ đọc dữ liệu, không chạy command lấy từ metadata:

```bash
python3 .sdlc-kit/scripts/validate.py --project . --framework
python3 .sdlc-kit/scripts/validate.py --project . --state .sdlc/state/payment-retry.json
```

Trong repository phát triển framework, validator nằm tại `.sdlc-kit/scripts/validate.py`;
development checks cấu hình tại `pyproject.toml` và `requirements-dev.txt`.
Artifact contracts và runtime state:
[`.sdlc-kit/contracts/README.md`](.sdlc-kit/contracts/README.md).

Prompt + JSON không chứng minh danh tính người duyệt, không ngăn mọi arbitrary
filesystem write và không phải tamper-proof enforcement. Static validation không
chứng minh một interactive run đã xảy ra. Commit/push/deploy/production containment,
destructive cleanup và dependency install cần ủy quyền riêng.

## Nguồn tham khảo và tài liệu

- [`.sdlc-kit/workflows/catalog.json`](.sdlc-kit/workflows/catalog.json): 22 atomic,
  7 lifecycle, 8 scenario; dùng chung 22 canonical phase contracts.
- [`.sdlc-kit/workflows/README.md`](.sdlc-kit/workflows/README.md): start/resume và phase protocol.
- [`.sdlc-kit/templates/`](.sdlc-kit/templates/): template gốc, stable IDs, dependencies,
  traceability, required sections và acceptance criteria.
- [`.sdlc-kit/references/README.md`](.sdlc-kit/references/README.md) và
  [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md): upstream pinned source,
  license, reuse/adaptation và provenance.
- Nội dung/coverage đối chiếu VSAF 6.19.0: discovery, PRD, architecture, SRS,
  test-design, implementation, review, ship và SRS chi tiết trong `write-srs`.
  Rich SRS là mức chi tiết chủ động áp dụng ở đây, không phải khẳng định template
  SRS nhẹ của master VSAF có cùng yêu cầu. Template được biên soạn riêng, không
  phân phối nguyên văn VSAF; thứ tự file giữ theo flow đã thống nhất.
- [`docs/framework-design/`](docs/framework-design/): thiết kế/evidence và addendum;
  trạng thái chấp thuận nằm ở approval record tương ứng, không suy ra từ tên file.
