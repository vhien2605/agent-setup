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

Yêu cầu: Node.js 18+, Python 3.10+ (validator cần thêm PyYAML: `python3 -m pip install PyYAML`;
installer sẽ nhắc nếu thiếu). Chạy trên Linux, macOS và Windows.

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

**Windows:** nếu máy không có lệnh `python3`, dùng `python` hoặc `py -3` ở mọi chỗ tài liệu
viết `python3`; `npx` tự tìm và in ra tên dùng được. Không cần đặt `PYTHONUTF8`. Các lệnh
`rm -rf`, `<` trong tài liệu chạy trong Git Bash. Nếu dùng chung repo với máy khác, thêm
`* text=auto eol=lf` vào `.gitattributes`: approval gắn với hash của file, đổi LF thành CRLF
làm hash lệch.

Sau khi cài, mở lại project hoặc session để Claude Code / OpenCode nhận lệnh mới.
Installer không ghi đè file có sẵn; nếu tên đã tồn tại, nó dừng trước khi ghi.

## Cách dùng

### Cách gọi lệnh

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

### Output mặc định: đúng 9 file feature, 3 file hotfix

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


Lệnh lẻ chỉ tạo/cập nhật file liên quan, không tạo ngay chín file trống. Cùng một
document được cập nhật qua nhiều phase; mỗi phiên bản đổi cần duyệt lại.
Mapping máy đọc: [`.sdlc-kit/contracts/output-map.json`](.sdlc-kit/contracts/output-map.json).

### Lệnh gộp lifecycle — 7 lệnh

Cột **Ghép từ lệnh lẻ** cho biết atomic commands tương ứng với các phase trong
lifecycle. Đây là bản đồ thành phần để dễ hiểu flow; khi gọi lifecycle, không cần tự
chạy các lệnh lẻ thành phần. Lifecycle thực thi phase trực tiếp, mỗi phase có
checkpoint riêng. Trong bảng dưới, tên file trần là file feature phía trên; hotfix
dùng section tương ứng trong bộ ba file của nó.

| Lệnh gộp | Ghép từ lệnh lẻ (atomic) | Flow | Output |
|---|---|---|---|
| `/sdlc-setup` | `/sdlc-onboard` → `/sdlc-constraints` → `/sdlc-domain` | onboarding → constraints → domain baseline | Shared overview/context, constraints, glossary, `AGENTS.md`, `CLAUDE.md`; không tạo thêm numbered feature doc |
| `/sdlc-spec` | `/sdlc-discover` → `/sdlc-brd` → `/sdlc-prd` | discovery → business → product | `01-discovery.md` → `02-prd.md` |
| `/sdlc-plan` | `/sdlc-domain` → `/sdlc-architect` → `/sdlc-srs` → `/sdlc-design` → `/sdlc-api-design` nếu cần → `/sdlc-test-design` → `/sdlc-tasks` | domain → architecture → requirements → design → interfaces nếu cần → test-design → planning | `03-design.md` + `04-epics.md` → `05-srs.md` → `06-testcases.md` → `07-impl-plan.md`; theo thứ tự VSAF: SRS suy ra từ PRD, ADR và epics |
| `/sdlc-build` | `/sdlc-implement` lặp cho từng vertical slice | implementation lặp theo vertical slice | Code/tests/migrations thực tế; TASK/TDD/evidence trong `07-impl-plan.md` |
| `/sdlc-test` | `/sdlc-verify` | Chỉ verification; hỏi có chạy E2E và đo tải không | Results/traceability trong `08-review.md`; không tự sửa code |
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

Mỗi pha chạy loại test nào:

| Pha | Luôn chạy | Phải hỏi trước | Không chạy |
|---|---|---|---|
| `/sdlc-build` | Unit test và integration test phủ code vừa thêm hoặc sửa; build/compile | Không có | Cả bộ test cũ, Playwright, đo tải |
| `/sdlc-test` | Toàn bộ unit test và integration test, một lần | Playwright, đo tải | Loại nào bạn không chọn |

Loại không chọn không chặn bước sau, nhưng báo cáo ghi rõ là chưa đo. Ghi sẵn trong lệnh thì
không bị hỏi, ví dụ `/sdlc-test payment-retry standard only e2e` hoặc `no e2e no load`.

Nếu thiếu prerequisite đã được duyệt, agent dừng để bổ sung; thứ tự câu lệnh
không thay thế validation. SRS phụ thuộc quyết định kiến trúc thì có preliminary
architecture checkpoint; plan phát hiện mâu thuẫn thì reopen SRS, không ép waterfall.

### Lệnh scenario — 8 lệnh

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


### Lệnh lẻ atomic — 22 lệnh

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

### Duyệt từng phase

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

Hộp duyệt chỉ dùng cho tài liệu. Code và test được kiểm bằng evidence thật (lệnh,
log, exit code, hash) theo **RED → minimal GREEN** từng vertical slice; câu hỏi về
lựa chọn kỹ thuật là câu hỏi riêng, không phải hộp duyệt.

### AGENTS.md và CLAUDE.md của dự án

Bước cuối của `/sdlc-setup` sinh hai file này để luật của dự án có hiệu lực ở mọi
phiên, kể cả khi bạn không gọi lệnh `/sdlc-*`. `AGENTS.md` gồm bối cảnh dự án,
ràng buộc và lệnh kiểm tra, thuật ngữ, luật riêng và quy tắc vận hành SDLC.
`CLAUDE.md` import `@AGENTS.md`.

Nội dung nằm giữa hai marker `sdlc-kit:agent-rules`. Phần bạn tự viết ngoài marker
được giữ nguyên. Muốn thêm luật, ghi gạch đầu dòng dưới mục `## Agent rules` trong
tài liệu overview hoặc constraints. Agent cập nhật lại sau mỗi phase đổi các tài liệu
đó; bạn cũng có thể chạy tay:

```bash
python3 .sdlc-kit/scripts/agent_rules.py check   # exit 3 nếu đã cũ hoặc chưa có
python3 .sdlc-kit/scripts/agent_rules.py sync    # chỉ viết lại phần giữa marker
```

Nếu ai đó sửa tay phần giữa marker, `sync` dừng lại (exit 5) và không ghi đè;
dùng `--force` khi bạn chắc chắn. Nếu bật hook bên dưới, session mới sẽ được báo
khi hai file này đã cũ.

### Knowledge graph cho code (tuỳ chọn, GitNexus)

[GitNexus](https://github.com/abhigyanpatwari/GitNexus) giúp agent tìm code và xem ảnh
hưởng trước khi sửa. Mặc định **không bật**; kit vẫn chạy đủ khi không có nó. Cài kit trong
terminal thì được hỏi ngay, và bạn đổi lại lúc nào cũng được:

```bash
npx @hienvm6/sdlc-kit code-graph choose    # hỏi bật hay không
npx @hienvm6/sdlc-kit code-graph status    # ENABLED, DISABLED hoặc UNDECIDED
```

> **Giấy phép:** GitNexus theo
> [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/),
> không cho dùng vào mục đích thương mại, ví dụ dự án của công ty, nếu chưa xin giấy phép riêng.

Chọn bật thì kit cài GitNexus cho riêng user của bạn (`~/.local`, khoảng 2 GB) nếu máy chưa
có. Lựa chọn lưu theo dự án trong `.sdlc/settings.json`. Khi chọn không bật, kit ghi
`DISABLED` và không nhắc lại.

```bash
python3 .sdlc-kit/scripts/code_graph.py sync               # index lại
python3 .sdlc-kit/scripts/code_graph.py query "tạo đơn"    # tìm theo khái niệm
python3 .sdlc-kit/scripts/code_graph.py impact OrderService
```

Index nằm trong `.gitnexus/`, không cần git. Nếu `sync` báo `DEGRADED` (thiếu extension FTS),
`query` theo từ khoá không dùng được; `context` và `impact` vẫn chạy.

**Bắt buộc khi đã bật:** sau lần `sync` thành công đầu tiên, checkpoint implement/refactor sẽ
FAIL nếu code đã đổi mà chưa index lại (`stale-code-graph`) hoặc chưa tra graph lần nào
(`code-graph-not-consulted`). Nếu bật hook bên dưới, agent cũng bị chặn dừng khi code mới hơn
index. Muốn tắt thì chạy `code-graph disable`.

### Luồng git khi build

Dự án có git thì mỗi task đi theo luồng: tạo nhánh → code và test → commit, push nhánh
→ bạn xem và nói OK → merge. Không có git thì làm trực tiếp.

```bash
python3 .sdlc-kit/scripts/git_branch.py start payment-retry --type feat
python3 .sdlc-kit/scripts/git_branch.py push                    # sau khi test pass và commit
python3 .sdlc-kit/scripts/git_branch.py merge --user-approved   # chỉ sau khi bạn OK
```

Checkpoint implement/refactor FAIL nếu code không ở nhánh task (`not-on-task-branch`)
hoặc chưa commit và push (`not-pushed`). Agent tự commit và push nhánh task, nhưng chỉ
merge khi bạn đồng ý. Script merge bằng merge commit, giữ lại nhánh, không force-push.
Nhánh mặc định được bảo vệ thì mở pull request. Không có remote thì chỉ làm ở nhánh local.

### Đóng scope đã nghiệm thu

Validator so hồ sơ của scope với code hiện tại, nên việc làm sau có thể làm một scope đã
xong bị báo lỗi. Đóng scope thì nó được kiểm theo đúng bản đã nghiệm thu, không cần git:

```bash
python3 .sdlc-kit/scripts/scope.py list                 # mọi scope và khả năng đóng
python3 .sdlc-kit/scripts/scope.py close payment-retry  # chỉ xem trước, chưa ghi gì
python3 .sdlc-kit/scripts/scope.py close payment-retry --response-ref "câu trả lời của bạn"
python3 .sdlc-kit/scripts/scope.py reopen payment-retry --response-ref "câu trả lời của bạn"
```

| Kết quả xem trước | Ý nghĩa |
|---|---|
| `READY` | Tài liệu, review và test khớp nhau, đóng được |
| `GAPS` | Có tài liệu sửa sau lần review cuối; đóng cần thêm `--accept-gaps` và sai lệch được lưu lại |
| `REFUSED` | Test đỏ, thiếu duyệt hoặc chưa qua verification; phải làm nốt |

Agent chạy các lệnh này sau khi hỏi bạn. Scope đã đóng vẫn báo lỗi nếu tài liệu hoặc state
của chính nó bị sửa.

### Sửa quy tắc chung của dự án

Overview, `CONSTRAINTS.md` và `GLOSSARY.md` là đầu vào của mọi scope. Khi sửa một file này,
bạn trả lời một lần: thay đổi ảnh hưởng tới scope nào.

```bash
python3 .sdlc-kit/scripts/scope.py amend CONSTRAINTS.md    # xem scope nào đang phụ thuộc
python3 .sdlc-kit/scripts/scope.py amend CONSTRAINTS.md --affects none \
  --summary "Thêm quy tắc đặt tên" --response-ref "câu trả lời của bạn"
```

Scope không bị nêu tên giữ nguyên phê duyệt; scope bị nêu tên phải kiểm lại các phase liên
quan. Chưa có quyết định thì mọi scope phụ thuộc vẫn bị coi là cũ, như trước.

### Tiếp tục khi đổi session hoặc crash

```bash
python3 .sdlc-kit/scripts/context.py save <scope> < summary.json   # lưu tiến độ
python3 .sdlc-kit/scripts/context.py read <scope>                  # đọc bản mới nhất
```

`read` trả `CURRENT`, `STALE` (kèm danh sách file đã đổi, exit 3) hoặc `MISSING`.
Snapshot chỉ là ghi chú điều hướng, không thay thế approval; agent vẫn kiểm tra lại
state. Không đưa secrets hoặc toàn bộ chat vào summary.

Muốn Claude Code tự đọc khi mở session và nhắc lưu khi dừng, thêm vào
`.claude/settings.json` của project (Windows không có `python3` thì đổi thành `python`):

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
python3 .sdlc-kit/scripts/validate.py --project . --framework
python3 .sdlc-kit/scripts/validate.py --project . --state .sdlc/state/<scope>.json
python3 .sdlc-kit/scripts/validate.py --version          # phiên bản kit đã cài
```

### Nâng cấp

Installer không ghi đè, nên nâng cấp là gỡ phần của kit rồi cài lại. Tài liệu trong `docs/`,
dữ liệu trong `.sdlc/` và phần bạn tự viết trong `AGENTS.md` được giữ nguyên.

```bash
rm -rf .sdlc-kit .claude/skills/sdlc-* .opencode/commands/sdlc-*.md
npx @hienvm6/sdlc-kit@latest
python3 .sdlc-kit/scripts/agent_rules.py sync
```

Chi tiết quy trình: [`.sdlc-kit/workflows/README.md`](.sdlc-kit/workflows/README.md).
Nguồn tham khảo: [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
