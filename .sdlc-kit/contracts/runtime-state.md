# Runtime state reference

The validator is read-only; the native agent persists state and actual decisions.
Schema version is `1`. All paths are contained project-relative paths. Hashes are
SHA-256 of actual file bytes, not fabricated example strings.

| Field | Shape |
|---|---|
| `schema_version` | `1` |
| `scope`, `workflow`, `phase`, `profile` | Scope slug, public workflow ID, canonical current phase ID, selected profile |
| `artifacts` | Array of `{id,path,contract,status,dependencies:[artifact-id],traceability:[entity-id]}` |
| `phase_artifacts` | Optional nonempty array of current phase output artifact IDs; default all artifacts |
| `approvals` | Array of `{phase,decision,artifacts:{id:sha256},dependencies:{id:sha256},timestamp,source,response_ref}` |
| `semantic_review` | `{status:PASS|FAIL|BLOCKED,artifact_hashes:{id:sha256},notes}` |
| `semantic_review.artifact_reviews` | `{artifact-id:{criterion-id:{status,rationale,sections:[actual-heading]}}}`; each selected content-profile criterion needs an inspected, grounded entry |
| `semantic_review.contract_hashes` | `{artifact-id:sha256-of-expanded-contract}` from `contract_fingerprint(load_contracts(framework_root)[contract_id])`; binds the actual content policy, not only document bytes |
| `evidence` | Array of `{kind,command,exit_code,output_path,artifact_hashes:{id:sha256},source_hashes:{project-relative-path:sha256}}` |
| `required_evidence` | Array of required evidence kind strings |
| `requirements` | Array of `{id,acceptance_criteria:[string],tests:[TC-id],tasks:[TASK-id],sources:[path],results:[result-id]}` |
| `test_cases` | Array of `{id,path,result_id}` |
| `tasks` | Array of `{id}` |
| `results` | Array of `{id,status:PASS|FAIL,evidence:zero-based-index}`, or `{id,status:NOT_RUN,kind:e2e|e2e-full|load}` for a test type the user left out; the review file must hold the matching `NOT_RUN` line |
| `source_files` | Optional extra tested project-relative source paths |

`decision` is exactly `Accept`, `Reject`, `Revise` or `Pause`. Review is a native
interaction branch, not an acceptance decision: retain it as a pending question
or response reference, then ask again. Persist only an actual response.
`source` identifies the native runtime; `response_ref` points to the actual tool
response, not a synthesized claim. The `artifacts` map covers the exact checkpoint
artifact set; `dependencies` snapshots its prerequisite artifacts. Keep approvals
separate from the artifacts they approve and preserve history.

Approval dependencies include **all transitive ancestors**; newest decision per
artifact wins. The latest decision for each `phase_artifacts` ID must have
`phase == state.phase`, even when bytes are unchanged since an earlier phase.
Prerequisite records remain in `artifacts` with their earlier valid acceptance;
they need not be reapproved as this phase's outputs. Keep YAML `status` as
IN_REVIEW after acceptance if already hashed:
effective acceptance derives from state, not an edit to approved bytes.
Semantic review has nonempty notes and `artifact_hashes` exactly matching the
complete current artifact set. Required evidence `source_hashes` covers every
requirement `sources` path, test case `path` and optional state `source_files`.

Read `content-quality.md` and `content-rules.json` for criterion-level review.
Missing criteria or section references block progression; a failing criterion
fails even when the top-level status claims PASS. N/A is a substantive
applicability rationale assessed by a reviewer, not a waiver or automatically
accepted status. Do not manufacture all-PASS reviews by enumerating profile IDs.

Before Accept, validate structure/semantics/evidence; missing approval yields
BLOCKED, which is expected at the pending checkpoint. After actual Accept, rehash,
persist, and rerun validation: completion requires PASS. Accept never converts a
failed mandatory check to PASS. Use a temporary sibling file and atomic rename for
current state; preserve historical records under `.sdlc/approvals/<scope>/`.

`python3 .sdlc-kit/scripts/scope.py close <scope>` writes `.sdlc/closed/<scope>.json`:
`{schema_version, scope, phase, closed_at, source, response_ref, state_sha256,
documents:{path:sha256}, gaps:[text], not_run:[text], git_head, kit_version}`. While it exists, the
validator checks only that the state and those documents are unchanged and reports
`closed-scope`, `closed-with-gap`, `closure-outdated` or `closed-document-changed`.
Reopening moves it to `.sdlc/closed/history/`. `scope.py amend <document>` writes
`.sdlc/amendments/<time>-<document>.json`: `{schema_version, path, from:sha256, to:sha256,
decision:"Accept", affects:[scope], summary, timestamp, source, response_ref}`. Both need
the reference of an actual user answer; never write them by hand.

Session context snapshots live in `.sdlc/context/<scope>/<UTC timestamp>.json`
and are navigation, not state: they carry a summary plus fingerprints of the state,
artifacts and source files, and are read newest-only through `context read`. A scope that
tracks more than 128 paths stores its code files as one compact record (`files`).
They never replace this state, approvals or evidence and carry no acceptance.

Source code, tests, editable API contracts and logs can participate in the artifact
set. Artifacts with contract `file` need no approval record: they are bound by
evidence whose `artifact_hashes` must equal the current hashes of the whole set. Use an applicable contract; plain executable files do not need Markdown
frontmatter. Dependency IDs refer to artifacts; requirement/test/task IDs belong
in traceability, not in the artifact dependency graph. Include cross-scope inputs
as resolvable artifact records with explicit scope qualification.

Evidence commands come from trusted project configuration and an accepted plan.
The validator never executes a metadata command. An evidence record must describe
a real execution; actual RED evidence can be retained as a non-mandatory historical
record, while required passing checks identify the current GREEN snapshot. Consult
validator behavior before placing intentional nonzero RED results among mandatory
evidence; preserve RED logs independently if that would make the gate fail.

## Unapproved initial state example

This illustrates shape, not approval or evidence. Replace scope/path/ID with actual
draft artifacts and persist to `.sdlc/state/<scope>.json`. Missing approval and
semantic review intentionally keep the checkpoint BLOCKED.

```json
{
  "schema_version": 1,
  "scope": "payment-retry",
  "workflow": "sdlc-feature",
  "phase": "discovery",
  "profile": "standard",
  "artifacts": [{
    "id": "payment-retry:discovery",
    "path": "docs/features/payment-retry/01-discovery.md",
    "contract": "discovery",
    "status": "IN_REVIEW",
    "dependencies": [],
    "traceability": []
  }],
  "phase_artifacts": ["payment-retry:discovery"],
  "approvals": [],
  "semantic_review": {
    "status": "BLOCKED",
    "artifact_hashes": {},
    "notes": "Draft awaits actual semantic review and native checkpoint."
  },
  "evidence": [],
  "required_evidence": [],
  "requirements": [],
  "test_cases": [],
  "tasks": [],
  "results": []
}
```
