# Artifact templates

Original framework templates; not copied VSAF artifacts. Select the contract ID
matching the filename (except `context`, `business`, etc. are logical artifacts,
not mandated output filenames). `.sdlc-kit/contracts/artifacts.json` is authoritative
for required metadata/headings and selected content profiles in
`content-rules.json`. Read `contracts/content-quality.md` at project kit root
before authoring. Each template's Purpose states intended use.

Before saving a real draft:

1. Replace every angle-bracket prompt and table guidance with scoped facts.
2. Set a stable artifact `id`, `scope`, status (`DRAFT` then `IN_REVIEW`) and
   dependency **artifact IDs**. Keep status bytes unchanged after approval:
   effective acceptance is derived from state.
   Add requirement/decision/test/task IDs to `traceability`; qualify other scopes.
   Runtime state additionally maps IDs to actual paths and contracts.
3. Retain required headings; fill them with substantive content, not empty tables.
   Conditional N/A needs rationale and reviewer. Write measurable acceptance
   criteria. Keep source links, evidence and assumptions distinct.
4. Run `python3 .sdlc-kit/scripts/validate.py --project . --state .sdlc/state/<scope>.json`,
   perform criterion-level semantic review with rationale and actual section
   references, present all paths/hashes and ask the native checkpoint.
   A draft template is neither approval nor evidence.

Per-US/FR/NFR/ADR/EPIC/STORY/TC/TASK records require their full labeled fields,
not only a summary row. Named tables require actual filled data rows. Fenced
examples and comments are not real content. A count of words/lines is not a
semantic gate. Later-phase evidence is authored only after real execution.

| Template / contract | Typical output |
|---|---|
| context | `docs/project/overview.md` |
| constraints | `CONSTRAINTS.md` |
| discovery | `docs/features/<scope>/01-discovery.md` |
| feature-product | `02-prd.md`, including business/BRD sections |
| feature-requirements | `05-srs.md` |
| domain | `GLOSSARY.md` or scoped domain model |
| feature-architecture | `03-design.md` (existing scopes retain recorded `03-adr.md`), including LLD/ERD/sequence/interfaces |
| epics | `04-epics.md`, outcome groups only |
| test-design | `06-testcases.md` |
| feature-plan | `07-impl-plan.md`, including TASK/TDD/implementation evidence |
| feature-review | `08-review.md`, including verification/traceability/specialists |
| release | `09-ship.md`, including completion/handoff |
| hotfix-analysis | `01-analysis.md`; hotfix review/ship: `02-review.md`/`03-ship.md` |

The output map is authoritative: exactly nine default feature Markdown documents,
three hotfix Markdown documents across a full lifecycle. Atomic commands update
only relevant files/sections. Phase-specific templates are **section references**,
not instructions to generate extra documents, even for lightweight profiles.
Later edits invalidate old snapshots: revalidate prior conclusions and reaccept
current bytes. Machine evidence/trace links live in `.sdlc`, not extra feature
JSON. Separate executable contracts/diagrams are conditional on actual need.
