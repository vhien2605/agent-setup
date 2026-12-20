---
id: artifact-naming-session-continuity:epics
status: IN_REVIEW
scope: artifact-naming-session-continuity
dependencies: [artifact-naming-session-continuity:architecture]
traceability: []
---
# Epics, stories and ownership

## Purpose
Chia PR-001..003 thành ba vertical slices. Canonical behavior ở PRD; TASK/TC
sẽ được xác định sau, không nhân bản backlog hoặc đặt tên test files ở đây.

## Epics and outcomes
### EPIC-001 — Naming dễ hiểu và continuity có kiểm soát
- Value: Developer dùng đúng design home; agent phiên mới biết next frontier mà không đọc history hoặc vượt quyền.
- Requirements: BR-001..003, PR-001..003, US-001..003; FR/NFR sẽ được SRS trace tới STORY.
- Scope: New-name routing với old-home compatibility; timestamp snapshots save/read; workflow check-in. Không migration/timer/auto-approval.
- Owner: Terra implement; parent orches/review/verification; user accepts.
- Dependencies: Accepted product/constraints và architecture checkpoint này; chưa có code authority.
- Definition of done: Các slice có real RED/GREEN/verification theo TC/TASK được duyệt, native slice acceptance; không còn blocking naming/selection/authority findings.

## Requirement coverage
| Requirement | Epic | Story | Gap |
|---|---|---|---|
| BR-001, PR-001, US-001 | EPIC-001 | STORY-001 | No product gap; compatibility choice đã native chọn |
| BR-002, PR-002, US-002 | EPIC-001 | STORY-002 | Schema/atomicity cần design trước code |
| BR-003, PR-003, US-003 | EPIC-001 | STORY-003 | Canonical revalidation protocol cần design/TC |

## Stories and ownership
### STORY-001 — Tạo design home mới mà resume work cũ được
- Source: US-001, PR-001, EPIC-001.
- Acceptance criteria: New-scope output map/guidance dùng 03-design.md; validator vẫn nhận canonical 03-adr.md hợp lệ của scope cũ; conflict không silent rename hoặc rewrite approval.
- Affected paths: .sdlc-kit/contracts/output-map.json, .sdlc-kit/scripts/validate.py, relevant .sdlc-kit templates/workflows/references/contracts, README.md.
- Owner: Terra code; parent verify mapping và historical-data exclusion.
- Dependencies: Accepted architecture/design/TC/TASK; độc lập storage nhưng không sửa song song shared guidance.

### STORY-002 — Save checkpoint và read newest-only
- Source: US-002, PR-002, EPIC-001.
- Acceptance criteria: CLI save/read tạo timestamp snapshots và đọc một newest body; invalid/path escape/torn/collision không publish sai hoặc fallback history; errors có oracle rõ.
- Affected paths: .sdlc-kit/bin/sdlc-kit.mjs, new .sdlc-kit/scripts/context.py, package.json, README.md.
- Owner: Terra code; parent verify CLI/atomic/read-boundary evidence.
- Dependencies: Accepted design/TC/TASK; tích hợp sau STORY-001 để một implementer giữ deterministic baseline.

### STORY-003 — Agent check-in đúng frontier
- Source: US-003, PR-003, EPIC-001.
- Acceptance criteria: Shared guidance bắt buộc read newest khi start/continue và save safe-boundary progress; freshness/canonical gate được revalidate; thiếu/hỏng/stale không biến thành completion/Accept.
- Affected paths: .sdlc-kit/workflows/README.md, .claude/skills/sdlc-governance/SKILL.md, relevant .sdlc-kit references/contracts/templates, provenance.json, README.md.
- Owner: Terra implement guidance wiring; parent review/verify; user giữ native approval.
- Dependencies: STORY-002 public seam và STORY-001 naming đã accepted; không tạo agent/provider config mới.

## Conflict map
| Path | Stories | Owner | Resolution |
|---|---|---|---|
| README.md | STORY-001, STORY-002, STORY-003 | Terra | Sửa tuần tự theo accepted slice, rehash/reverify mỗi checkpoint |
| Shared workflows/contracts/references | STORY-001, STORY-003 | Terra | Naming slice trước; context wiring sau storage đã verify |
| CLI/context module/package allowlist | STORY-002 | Terra | Một owner; không parallel edit cùng module |
| Governance/provenance | STORY-003 | Terra | Refresh local covered hashes sau edits; không đổi upstream hashes |

## Slice relationships
STORY-001 là tracer bullet đầu tiên: output routing → validation → usage với
old/new paths. STORY-002 tiếp theo mang persisted context qua public CLI.
STORY-003 dùng CLI đã có để cập nhật shared agent protocol, không chỉ để một
helper không ai gọi. Không layer-first parallel coding; Terra nhận từng TASK
đã duyệt và parent giữ checkpoint/verification độc lập.

## Acceptance criteria
- Mọi PR/US/BR được cover, không để continuity safety là undocumented follow-up.
- Affected source paths có một owner và shared-file ordering rõ.
- Tasks/test paths không được tự tạo trước accepted test-design/planning.
- Epic/story text là planned work, không evidence đã implement.
