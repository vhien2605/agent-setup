# Artifact content floor

## Authority and scope

Read this before drafting or reviewing any numbered feature/hotfix document.
`artifacts.json` selects content profiles in `content-rules.json`; the aggregate
templates selected by `output-map.json` are the authoring authority. Older
phase-specific shells are section references, not permission to produce a
thinner aggregate document. Keep the agreed flow order and nine/three-file count.

The output contract covers CONTENT, not only headings or document length.
Write in the user's/project's language; preserve parser-required section titles,
table columns and record bullet labels. Do not copy template instructions into
the deliverable or manufacture research, questions, findings, approvals or logs.
Small scope reduces the number of actual records, not the required fields of
each applicable record.

## Required coverage by canonical document

| Output | Minimum substantive coverage |
|---|---|
| `01-discovery.md` | Actual clarification/source log; problem/stakeholders; existing-system evidence; credible alternatives and proceed/pivot/stop rationale; scope, assumptions, risks and owned unknowns. |
| `02-prd.md` | Document/input control; measurable business outcomes/rules; actors/journeys; prioritized PRs and per-US acceptance criteria; validation/adversarial findings; blast-radius/impact assessment. |
| `05-srs.md` | Ordered chapters 0–11: control, introduction, business context, system overview, data, FR, state/behavior, rules/validation, NFR, constraints/interfaces, RTM, appendix. Each FR/NFR needs detailed fields; impact and owned questions belong in the appendix. |
| `03-design.md` (legacy `03-adr.md`) | Observed current state/drivers; real design clarifications; context/trust/data boundaries; actual decisions with alternatives/rationale/consequences; design/interface tables at their checkpoints; failure behavior and readiness gaps. |
| `04-epics.md` | Value-oriented epics; requirement coverage; source stories with acceptance and file ownership; shared-path conflict resolution and slice dependencies. |
| `06-testcases.md` | Every TC's requirement, priority/type, preconditions, concrete data, ordered steps, expected result, independent oracle and automation frontier; negative/boundary analysis and coverage matrix. |
| `07-impl-plan.md` | Every TASK's behavior, FR/NFR/TC links, paths, dependencies, validation and done criterion; planned vs actual changes; real RED/GREEN logs only when executed; deviations and recovery. |
| `08-review.md` | Fixed review baseline; actual commands/environment/status/log/hash; full requirement-to-test/task/source/result links; separate review axes, severity/location/resolution; security/performance evidence and explicit limitations. |
| `09-ship.md` | Readiness versus operational authority; real release status; deploy/migrate/recover verification; ownership; commit/handoff inclusion policy; final traceability and reproducible post-pull steps. |

## Phase-aware completion

A shared file can be authored in stages. Domain content alone in `03-design.md`
is a **domain draft**, not an approved architecture. Business sections alone in
`02-prd.md` are not a completed PRD. Label the frontier explicitly.

Planning must NOT fabricate later RED/GREEN results. Verification must NOT
pretend code-review/security/performance were already run. `by_phase` rules add
the relevant tables/criteria only at their producing checkpoint.

Conversely, a current-phase requirement cannot be deferred merely by writing
"design will decide" if that leaves its observable behavior ambiguous. Decisions
that genuinely belong later have an owner/frontier and do not masquerade as an
implemented or accepted fact. Material ambiguity blocks the current gate.

Conditional models (database, events, migration, external API, diagram, UI)
need a project-specific applicability reason, evidence and reviewer. A bare
`N/A`, an empty mandatory row or a generic "not needed" is not sufficient.
The reviewer can PASS an applicability check only after evaluating that rationale;
mandatory behavioral/approval/evidence controls are never waived.

## Deterministic versus semantic checks

The executable validates:

- Named sections have content outside fenced examples/comments.
- SRS chapters 0–11 appear in the specified order, not just somewhere in a file.
- Required tables have the specified columns, actual rows and filled cells.
- Required FR/NFR/US/ADR/EPIC/STORY/TC/TASK records have their mandatory fields.
- Implementation-only evidence structure is not demanded during planning.
- The semantic review covers every selected criterion with rationale and actual
  section references, bound to current artifact AND content-contract hashes.

It does **not** prove that filled prose is correct, that a source is trustworthy,
that two documents agree, that a test oracle is independent, that a reviewer is
human, or that an executable run really happened. Those require real review,
source inspection, execution evidence and native acceptance. No word-count,
line-count or empty-table padding can substitute for them.

## Criterion-level review record

`semantic_review.artifact_reviews` maps stable artifact IDs to criterion IDs
listed in the selected content profile. Example shape only:

```json
{
  "artifact-id": {
    "frs_have_independent_oracles": {
      "status": "PASS",
      "rationale": "Actual project-specific observation explaining the conclusion.",
      "sections": ["Functional requirements"]
    }
  }
}
```

Populate this only after inspecting the actual sections. Preserve FAIL/BLOCKED
criteria and findings; do not generate automatic all-PASS entries from the
contract. A top-level `status: PASS` plus "reviewed" is insufficient. Every
referenced section must exist. A newer document requires re-review and new
native hash-bound acceptance; a strengthened content standard reopens affected
old drafts rather than retroactively blessing them.

`semantic_review.contract_hashes` maps the same artifact IDs to the actual result
of `contract_fingerprint(load_contracts(framework_root)[contract_id])`. This binds
the expanded contract, machine rules and this authoring/review policy's digest.
A policy change blocks an old
review even when document bytes are unchanged. Do not calculate a new hash merely
to refresh a PASS claim: inspect against the changed criteria and seek acceptance.

## Project-root library rule

Install the kit once at the working project's root and reuse it across all
features/phases. Read contracts, templates and validators from that root.
Do not run npm installation or clone/copy a kit into each feature/docs directory.
An isolated integration-test fixture may install a kit explicitly to test the
installer, but that is a named test setup, never a normal phase action.

## Reference alignment

Coverage was inspected against the pinned VSAF 6.19.0 discovery/PRD/architecture/
SRS/test-design/implementation/review/ship procedures and the richer
`write-srs/srs-feature-template.md`. The rich SRS is an intentional content
floor here, not a claim that VSAF's lighter master-flow SRS requires the same
template. These contracts/templates are authored locally; VSAF bodies are not
redistributed. Original research and license boundaries remain in
`docs/framework-design/vsaf-artifacts.md` in the framework repository, not npm.

## Upstream defects
A defect, contradiction or undeclared assumption found in an earlier document is a
reopen request to the owning phase, not a local workaround. Record it, stop, and let the
owner fix the source or explicitly accept a deviation. Names of test files belong to
`06-testcases.md` (epics name source paths only); the plan reuses them.

## Proportionality
Depth follows the selected profile and real risk, not a quota. One FR, EC or TC per
distinct observable behavior; vary boundary values inside one record instead of
cloning it; cite upstream content by ID rather than restating it; omit a section's
extra rows when it would only repeat another section. A bounded local demo does not
need the depth of a production auth service; when depth exceeds risk, merge records and
say so. Never pad to look thorough and never cut a real failure path to look brief.

## Owners and roles
Owner, reviewer and author fields name a real role or person taken from the project's
documents or decisions (for example "project owner", "verification owner"). Never
invent personas such as "Developer A" or "Developer B"; if no implementer is assigned,
write "implementation owner (unassigned)".

## Cross-document consistency
Documents of one feature are written in VSAF order (PRD, then ADR with epics, then SRS,
then test cases, plan, review, ship) and each is the authority for what it
owns: the SRS owns FR/NFR/EC/RULE/UC, the PRD owns BR/PR/US, the ADR owns routes,
field names, status codes, cookie and variable names, epics own STORY, test design owns
TC and planning owns TASK. A later document MUST reuse an earlier document's exact
names, paths, field names and codes and MUST NOT restate them differently. If two
documents disagree, record the conflict with an owner instead of choosing silently.
The validator rejects any cited ID that its owning document does not define
(`dangling-identifier`); name and value agreement is checked by the semantic criterion
`shared_names_routes_fields_and_codes_agree_across_documents`, which a reviewer must
ground in concrete sections of both documents.
