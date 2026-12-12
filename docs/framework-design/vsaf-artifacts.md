# VSAF published-package artifact research

## Scope and provenance

Research for `yeu-cau.md` §§2, 4, 8, 17, 19. VSAF is a **secondary reference for outputs and handoffs**, not the proposed framework's engineering methodology or runtime. This note contains original analysis, identifiers, and file-path references; it does not reproduce upstream template bodies or implement the framework.

The actual npm tarball was downloaded and inspected, not installed. No package scripts or bundled executables were run.

| Field | Verified value |
|---|---|
| Package | `@ngocsangairvds/vsaf` |
| Published version | `6.19.0` |
| Registry version record | <https://registry.npmjs.org/@ngocsangairvds/vsaf/6.19.0> |
| Tarball | <https://registry.npmjs.org/@ngocsangairvds/vsaf/-/vsaf-6.19.0.tgz> |
| Registry `gitHead` | `a0a1c52e5d5a47efca300665477d12fca06bf0cd` |
| Registry `dist.integrity` | `sha512-vu1T4Z7TUUBU7RhUKtOsfsKeGVOcsckJBWx3j4lBZM9s1eoYucBT+eiiLb+DtMWFa09ZTh3siKiJEnGlbYkdtQ==` |
| Registry `dist.shasum` | `13665c4e670f45a9dcfcd57d0a6cb5196d4ea7cc` |
| Downloaded bytes | `6117608` |
| Archive entries | `3457` |
| Local evidence directory | `/tmp/opencode/vsaf-6.19.0-ndga46vx/` |
| Saved registry response | `registry-version.json` inside that directory |
| Saved archive | `vsaf-6.19.0.tgz` inside that directory |
| Extracted package root | `extracted/package/` inside that directory |

Python `hashlib` independently recomputed SHA-512 (base64 SRI format) and SHA-1 over the downloaded bytes; both equal the registry values. The registry `gitHead` equals the requested revision. This verifies downloaded-byte consistency with registry metadata, **not** a signed source-to-build attestation.

Extraction first checked every member: only regular files/directories; relative paths under `package/`; no absolute paths, `..`, symlinks, hardlinks, or special files. Extraction then used Python tarfile's `data` filter. Temporary evidence is not a durable project dependency.

All package-relative paths below are relative to this extracted package root. `S/` abbreviates `skills/sdlc/`; `N/` abbreviates `skills/NTAPP/.agent/skills/`. Citations identify the actual published files, not presumed GitHub equivalents.

## License findings and reuse boundary

- The registry version record declares `license: MIT`; the published `package.json:45` independently declares `MIT`.
- A case-insensitive recursive filename inspection found **no package-level LICENSE or COPYING file**. The only filename containing “license” is `packages/web/dist/web/3rdpartylicenses.txt`.
- That file contains third-party web dependency notices (for example, an Angular MIT notice with Google's copyright). It is **not** a VSAF copyright/license grant for every bundled skill, template, imported document, or asset.
- Therefore distinguish **declared package metadata** from **verified license text and attribution coverage**. The publication includes multiple packs and embedded upstream material; the metadata alone is insufficient evidence that all such material can be redistributed under one notice.
- For this task: inspect behavior and artifact organization, cite provenance, and author original contracts/templates. Do not vendor VSAF content. Any future textual/code reuse needs a separate rights/attribution check and appropriate permission, consistent with `yeu-cau.md:179–181`.

## What is actually published

The archive root contains `package.json`, `README.md`, `telemetry.defaults.json`, `packages/`, and `skills/`. Although `package.json:20–27` lists root `workflows` and `commands` among publish inputs, **neither root directory exists in this tarball**. The SDLC workflow definitions are actually under `S/workflows/`.

`S/pack.yaml:1–8` identifies the bundled SDLC pack as version `1.2.0`, distinct from npm package version `6.19.0`. Its skill inventory includes setup/onboarding, the main feature lifecycle, hotfix, and diagnostics; bundled supporting skills include BMAD, Matt Pocock-related skills, and automation testing. Do not equate the package version, pack version, and individual skill versions.

Actual command evidence:

- `S/workflows/master-sdlc.yaml` invokes names such as `sdlc-discovery`, `sdlc-prd`, `sdlc-architecture`, `sdlc-srs`, `sdlc-test-design`, `sdlc-implement`, `sdlc-review`, `sdlc-feature-complete`, and `sdlc-ship`.
- A published embedded command wrapper exists at `skills/NTAPP/.vsaf/commands/sdlc-prd.md:1–7`; it maps to `skill: sdlc-prd`. Other wrappers are in that same embedded directory.
- These are evidence of the package's own command conventions, **not proof of native OpenCode/Claude Code compatibility**, and not a recommendation to reproduce its loader or CLI.

## Main feature artifact-producing phases

Common document root: `.vsaf/docs/features/{feature-name}/`. Most phase skills also read root `CONTEXT.md` and `.vsaf/docs/STATUS.md`, and update the status tracker at exit.

| Phase / command | Required context / handoff | Actual persistent outputs | Evidence |
|---|---|---|---|
| Initialize / `sdlc-init` | Project; setup prerequisites | `.vsaf/docs/STATUS.md`, `.vsaf/docs/KNOWLEDGE.md`, feature/hotfix/onboarding directories, root `CONTEXT.md`; `.gitignore` updates | `S/init/SKILL.md:26–127` and later gitignore step |
| Document onboarding / `sdlc-onboard-docs` | Existing project documents or external document imports | `.vsaf/docs/onboarding/doc-imports/{name}.md` when imported; `graphify-out/graph.json`; root `CONTEXT.md` vocabulary | `S/onboard-docs/SKILL.md:24–107` |
| Code onboarding / `sdlc-onboard-code` | Code repositories plus document graph | `.vsaf/docs/onboarding/env-setup.md`, technical context in `CONTEXT.md`, code index; environment/setup evidence | `S/onboard-code/SKILL.md:32–190` |
| Discovery / `sdlc-discovery` | Feature request, existing status/context, domain/code knowledge | `01-discovery.md`: clarification evidence, problem/options, domain research, existing-code assessment, optional PRFAQ, proceed/pivot/kill recommendation | `S/discovery/SKILL.md:29–37, 110–167` |
| Product requirements / `sdlc-prd` | `01-discovery.md` | `02-prd.md`: clarification log, requirements/user stories, validation, adversarial findings, change impact, approval marker | `S/prd/SKILL.md:34–153` |
| Architecture / `sdlc-architecture` | `02-prd.md` **with approved gate** | `03-adr.md` and `04-epics.md`: architectural rationale/readiness and vertical-slice stories/file ownership conflict map | `S/architecture/SKILL.md:32–37, 100–178` |
| Software requirements / `sdlc-srs` | `02-prd.md`, `03-adr.md`, `04-epics.md` | `05-srs.md`: FR/NFR identifiers linked to user stories, interfaces, constraints, pre/postconditions, edge cases, approval marker | `S/srs/SKILL.md:26–109` and output section |
| Test design / `sdlc-test-design` | `05-srs.md` **with approved gate** | `06-testcases.md`: requirement-based test cases, target coverage, TC→FR/NFR→US traceability matrix | `S/test-design/SKILL.md:24–126` |
| Implementation / `sdlc-implement` | `06-testcases.md`, `03-adr.md`, `04-epics.md` | `07-impl-plan.md` containing granular tasks/TDD log; source, executable tests; build/run/test evidence | `S/implement/SKILL.md`, entry, task-planning, build-verification, and output sections |
| Review / `sdlc-review` | `05-srs.md` plus feature-branch code diff | `08-review.md`: verification, categorized findings/remediation, quality gate, impact, optional debate, approval marker | `S/review/SKILL.md`, entry/output/gate sections |
| Completion / `sdlc-feature-complete` | `08-review.md` **with approved gate** | Updated root `CONTEXT.md`, `.vsaf/docs/KNOWLEDGE.md`, local knowledge/code indexes, `STATUS.md` with knowledge-updated timestamp/status; **no numbered completion document** | `S/feature-complete/SKILL.md`, entry, steps 2–5, output |
| Ship / `sdlc-ship` | Approved review **and** knowledge-updated status | `09-ship.md`: PR links, merge choice, commit scope, final evidence, traceability, local reindex instructions; completed status | `S/ship/SKILL.md`, flow detection, entry, ship-report, exit sections |

Important distinctions:

1. VSAF's main flow has **nine numbered feature files, not one file per phase**: architecture produces two; completion updates shared artifacts rather than creating a numbered file.
2. The implementation plan is produced **inside implementation**, after test design. The requested framework can move planning earlier without pretending this is VSAF's actual sequencing.
3. There is no main-flow `08-test-report.md`, `09-review.md`, standalone LLD, standalone BRD, or mandatory standalone HLD in the SDLC sequence above. The requested spec's illustrative filenames must not be presented as observed VSAF filenames.
4. Code onboarding explicitly says `env-setup.md` is its only new Markdown document and prohibits creating `project-overview.md` or `codebase-map.md` (`S/onboard-code/SKILL.md:190–191`). The target's project-overview requirement is therefore an independent adaptation.
5. Requirement identifiers and traceability are principally embedded in existing documents, not a separate mandatory traceability service.

## Actual workflow dependencies and gates

`S/workflows/master-sdlc.yaml:4–102` declares:

```text
discovery → prd → prd-gate → architecture → srs → srs-gate
  → test-design → implement → test-gate → review → drift-check
  → review-gate → e2e → complete → ship
```

The review gate depends on **both** review and drift-check. The configured test command is required; test failure loops to implementation with a maximum of three retries. PRD/SRS/review gate nodes ask for human decisions and update approval markers. E2E can stop after generating cases when the app or credentials are unavailable without failing the whole pipeline (`master-sdlc.yaml:83–90`).

Smaller published workflow compositions:

| Definition | Handoff |
|---|---|
| `S/workflows/sdlc-thinking.yaml` | Discovery → PRD |
| `S/workflows/sdlc-design.yaml` | Architecture → SRS |
| `S/workflows/sdlc-testcase.yaml` | Test design alone |
| `S/workflows/sdlc-build.yaml` | Implementation → configured test gate, retry implementation |
| `S/workflows/sdlc-qa.yaml` | Review → completion → ship |
| `S/workflows/master-sdlc-to-srs.yaml` | Discovery through approved SRS, then drift check |
| `S/workflows/onboarding.yaml` | Onboarding composition; inspect alongside the individual onboarding skills |
| `S/workflows/hotfix.yaml` | Analyze → RED → GREEN → configured test gate → review → ship |
| `S/workflows/hotfix-tdd.yaml` | RED → GREEN → configured test gate |
| `S/workflows/drift-check-only.yaml` | Standalone drift assessment |
| `S/workflows/automation-test.yaml` | Project/domain docs → scenarios → strategy → platform selection → selected automation branch(es) → Jenkins |

**Limit of evidence:** these are inspected declarative definitions and prompt contracts, not executed end-to-end behavior. A `depends_on` edge alone does not establish that a rejected human gate blocks all downstream execution. Smaller flows do not all contain the master flow's explicit human-gate nodes. No enforcement claim is made here.

## Template inventory

### Main SDLC templates and optional validation

| Published resource | Artifact role and adaptation signal |
|---|---|
| `S/init/SKILL.md` | Inline shared status/knowledge/context skeletons; maintain project state separately from feature documents |
| `S/{discovery,prd,architecture,srs,test-design,review,ship}/SKILL.md` | Inline phase-specific document skeletons; paths and handoff expectations live in the phase skill |
| `S/write-srs/srs-feature-template.md` | Feature SRS v6, twelve top-level sections numbered 0–11: document governance, introduction, business/system context, provisional data model, FR, behavior/state, rules, NFR, constraints, RTM, appendix |
| `S/write-srs/srs-system-template.md` | System SRS v2: system profile, cross-module overview/integration, module requirements, NFR, constraints, RTM, appendices; baseline written once and referenced by feature SRS |
| `S/write-srs/workflow.md:1–11, 55–66, 127, 244, 278–316` | Feature output remains `05-srs.md`; optional system output `.vsaf/docs/{system-srs-file}.md`; consult prior feature SRS and metadata for reuse, not wholesale duplication |
| `S/validate-srs/workflow.md` and `steps-v/step-v-01-discovery.md:169–198` | Separate validation workflow creates `05-srs-validation-report.md`, detects prior reports and can compare against them |
| `S/validate-srs/steps-v/step-v-10-report.md:11–23` | Eight dimension-specific `findings-*.yaml` files in validation working context feed a consolidated report; not eight required permanent engineering documents |
| `S/bmad-create-prd/templates/prd-template.md` | Minimal progressively filled PRD shell with workflow/input metadata |
| `S/bmad-create-architecture/architecture-decision-template.md` | Architecture decision shell with workflow/input metadata |
| `S/bmad-create-epics-and-stories/templates/epics-template.md` | Requirements inventory, FR coverage map, epics and stories |
| `S/bmad-check-implementation-readiness/templates/readiness-report-template.md` | Readiness assessment shell |
| `S/bmad-domain-research/research.template.md` | Research artifact metadata and overview |
| `S/bmad-brainstorming/template.md` | Brainstorming session artifact shell |
| `S/bmad-prfaq/assets/prfaq-template.md` | Optional product narrative, external/internal questions, verdict |

The richer SRS authoring workflow is distinct from the lightweight `S/srs/SKILL.md`; the master workflow's actual command is `sdlc-srs`, not `sdlc-write-srs`. Do not silently substitute the richer template while claiming the master requires it.

Feature SRS adaptations worth evaluating: applicability profiles; explicit N/A reasons; draft/standard/full depth; assumptions with owner/deadline/status; decision log distinct from change log; technical impact matrix; observable behavior; unresolved questions; optional machine-readable reuse metadata. These are observed in `S/write-srs/SKILL.md:3–46` and its two templates. Its PlantUML-only convention is **not** a target-framework obligation.

### Additional bundled NTAPP artifact references

These are genuinely in the tarball, but belong to a separate, heavier embedded pack. They are useful for artifact coverage gaps (HLD, detailed design, domain modeling, UX, machine-readable test assets), not a replacement for the requested lightweight engineering core.

| Resource under `N/` | Observed output/reference |
|---|---|
| `NTAPP-system-overview/SKILL.md`, `templates/{per_repo,cross_system}.md` | Per-repository overview and cross-system contract matrix under `NTAPP-output/Stage_1_Discovery/system_overview/`; baseline vs overview modes |
| `NTAPP-architecture-design/SKILL.md`, `templates/{architecture_design_final_template,module_0_template,coverage_matrix_wbs}.md` | HLD, common architectural baseline, coverage/WBS references |
| `NTAPP-dd-design/SKILL.md`, `templates/{context_map,context_bc,aggregates,events,maturity,target,migration}_template.md` | Canonical domain artifacts under `{planning_artifacts}/domain/`, with bounded-context refresh rather than mandatory full regeneration |
| `NTAPP-feature-design/templates/master_detailed_design_v4_template.md` | Detailed feature design template |
| `NTAPP-technical-design/templates/techspec_v3_ultimate_template.md` | Technical design template |
| `NTAPP-ux-sketch/SKILL.md`, `templates/ux-sketch-template.md` | `ux_sketch.md` plus retained HTML preview; optional early UX artifact |
| `NTAPP-ux-design/SKILL.md`, `templates/{ux-design-spec,ux-conventions}-template.md` | Per-feature-batch `ux_design.md`, project-singleton `ux_conventions.md`; reuse shared conventions rather than clone per slice |
| `NTAPP-qa-audit/SKILL.md`, `templates/qa_report_template.md` | `{id}_qa_report.md` before case design, identifying gaps and questions |
| `NTAPP-qa-generate-testcase/SKILL.md`, `references/templates/` | `{id}_testspec.feature`, `{id}_detailed_test_manual_testcase.md`, `{id}_fixtures.yaml` under `{qa_artifacts}/{id}/`; one identifier across executable scenario, human view, and data |
| `bmad-code-review/templates/review_report_template.md` | Additional review report template |
| `bmad-document-project/templates/` | Project overview, source tree, index, deep dive, and machine-readable scan report schema |

This is an artifact-focused inventory, not an exhaustive audit of every bundled pack or third-party dependency. None of these template bodies has been copied into this project.

## Feature completion and knowledge synchronization

Observed contract in `S/feature-complete/SKILL.md`:

1. Require an approved feature review.
2. Read all feature artifacts; add genuinely new terminology to root `CONTEXT.md`, avoiding duplicates.
3. Append lessons, significant architectural rationale, and implementation gotchas to `.vsaf/docs/KNOWLEDGE.md`; prior knowledge entries are append-only.
4. Refresh the GitNexus code index before rebuilding the documentation-only Graphify graph.
5. Verify the new terms/patterns/artifact relationships appear in that graph.
6. Set the shared status tracker to knowledge-updated and record a timestamp.
7. Ship only after that status is present, so shared knowledge travels with the PR.

`S/ship/SKILL.md` excludes `graphify-out/` and `.gitnexus/` from committed deliverables and includes a local reindex instruction for reviewers.

**Inconsistencies to resolve rather than copy:**

- `init` and completion use root `CONTEXT.md`, but completion's graph-rebuild scope is `.vsaf/docs/` while also describing CONTEXT as an input. Ship's commit-scope prose similarly treats context as if under `.vsaf/docs/`. The target needs one unambiguous canonical path and explicit inclusion in knowledge synchronization.
- Completion permits directly supplementing graph JSON when verification finds missing nodes/edges. Do not adopt unsupported graph claims or manual synthetic links without provenance; optional derived indexes must remain rebuildable from authoritative artifacts.
- Hotfix ship intentionally bypasses feature-complete and its knowledge status check. The target should instead make hotfix knowledge synchronization proportional to impact, not silently omit it.
- Approval-marker text and status rows do not bind approval to artifact bytes. The target specification's content-hash approvals/invalidation need independent design.

## Hotfix, verification, drift, and automation outputs

- Hotfix analysis takes the tester's report and writes `.vsaf/docs/hotfixes/{bug-id}/01-analysis.md` with reproducibility, hypotheses, root cause, affected paths, impact, and minimal-fix strategy (`S/hotfix-analyze/SKILL.md`).
- RED/GREEN produce a regression test and minimal code fix; the hotfix workflow then runs the configured test command (`S/hotfix-red/SKILL.md`, `S/hotfix-green/SKILL.md`, `S/workflows/hotfix.yaml`).
- Hotfix review writes `02-review.md`; ship writes `03-ship.md` in the same hotfix directory (`S/hotfix-review/SKILL.md`, `S/ship/SKILL.md`). This is a distinct three-document workflow, not the nine-file feature workflow.
- Drift check derives document comparisons from workflow dependencies and writes `.vsaf/telemetry/drift.json`; it is read-only with respect to feature artifacts (`S/drift-check/SKILL.md:24–79`). Adapt the idea of dependency-aware staleness checks, not its telemetry infrastructure.
- The E2E bridge takes an approved `05-srs.md` and optional `06-testcases-e2e.md`; creates a project-domain skill, `docs/test-cases/{FEATURE}/{FEATURE}.md`, optional `docs/test-strategy/{FEATURE}/strategy.md`, Robot tests and optional Jenkins integration; writes traceability pointers (`S/sdlc-e2e/SKILL.md`). These are **additional** outputs, not replacements for `06-testcases.md`.
- No executed tests, generated production artifacts, successful deployments, or real user approvals are claimed by this inspection.

## Sample observed output organization

The following tree summarizes path conventions observed above; it is not copied template content or a request to install VSAF.

```text
project/
├── CONTEXT.md
├── .vsaf/
│   ├── docs/
│   │   ├── STATUS.md
│   │   ├── KNOWLEDGE.md
│   │   ├── onboarding/
│   │   │   ├── doc-imports/<name>.md
│   │   │   └── env-setup.md
│   │   ├── features/<feature>/
│   │   │   ├── 01-discovery.md
│   │   │   ├── 02-prd.md
│   │   │   ├── 03-adr.md
│   │   │   ├── 04-epics.md
│   │   │   ├── 05-srs.md
│   │   │   ├── 05-srs-validation-report.md  # optional separate validation
│   │   │   ├── 06-testcases.md
│   │   │   ├── 07-impl-plan.md
│   │   │   ├── 08-review.md
│   │   │   └── 09-ship.md
│   │   └── hotfixes/<bug>/
│   │       ├── 01-analysis.md
│   │       ├── 02-review.md
│   │       └── 03-ship.md
│   └── telemetry/drift.json
├── graphify-out/                         # local derived index
└── .gitnexus/                            # local derived index
```

## Adaptation recommendations for the requested design

1. **Keep VSAF secondary.** Use Addy Osmani/Matt Pocock for engineering behavior. Extract only output roles, explicit prerequisite checks, phase-local save/resume, and knowledge handoff concepts from this research.
2. **Retain feature isolation and baseline reuse.** Use the target's `docs/project/`, `docs/features/<id>/`, `docs/hotfixes/`, and `docs/releases/` conventions as appropriate; keep reusable templates outside generated documents. Do not reproduce `.vsaf` runtime structures.
3. **Make scope determine artifacts.** A feature delta plus referenced baseline can replace duplicated BRD/PRD/SRS/HLD text. Use fuller system SRS/HLD only where warranted; use hotfix-scale artifacts for small urgent fixes.
4. **Do not conflate filenames with contracts.** Establish stable artifact IDs and canonical paths, then document any renumbering. Preserve distinguishable discovery, requirements, architectural decisions, tasks, test design, verification, review, and release evidence even when grouped into fewer files.
5. **Give each fact one owner.** Shared vocabulary in `GLOSSARY.md`; operating/project context in the chosen overview; enduring lessons in one `KNOWLEDGE.md`; ADRs as referenced decisions; feature-specific requirements/tests as deltas. Cross-reference instead of cloning.
6. **Separate plan and evidence.** Publish the implementation plan before BUILD. Persist actual test results and verification evidence, rather than interpreting a planned test case or an agent's quality estimate as a successful test run.
7. **Strengthen approval controls.** Native structured Accept/Reject/Revise at every applicable artifact phase, including composite flows. Store artifact hashes, decision identity/time, validation evidence, and invalidate dependent approvals after material changes. Prompt markers alone are not hard enforcement.
8. **Make knowledge synchronization explicit but index tooling optional.** Completion should list changed shared documents and unresolved follow-ups. Optional indexes are rebuildable local outputs, not mandatory infrastructure or a second source of truth.
9. **Keep editable contracts and diagrams.** Borrow the separation of prose, scenario source, fixtures, and canonical identifiers; choose Mermaid/PlantUML/OpenAPI/AsyncAPI by need. Do not impose NTAPP's template size or VSAF's graph/index dependencies.
10. **Add missing release contracts independently.** Deployment readiness, migrations/backfill, rollback, release notes, and incident learning need explicit target coverage; the main VSAF `09-ship.md` is mostly a PR/shipping record, not proof of a complete release-management contract.

## Inspection outcome

Actual published bytes and both registry digests verified; requested `gitHead` confirmed; artifact phases, exact names, dependencies, templates, completion behavior, and important inconsistencies recorded with package-internal evidence. Only this research note was added. No framework implementation, npm installation, script execution, or commit was performed.
