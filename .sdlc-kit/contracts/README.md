# Contract map

Framework-owned **static** contracts:

- `phases.json`: `{schema_version: 1, phases: [...]}`. Each phase has `id`,
  string-array `inputs`, output contract ID array `outputs`, procedure ID arrays
  `skills` / `conditional_skills`, semantic `gate`, `checkpoint`, `next`.
- `artifacts.json`: `{schema_version: 1, contracts: {<contract-id>: {...}}}`.
  Each contract has `required_sections`, `required_metadata` and
  `requires_acceptance_criteria`, plus optional `content_profile` (name or array).
  Markdown headings match sections exactly.
  Template paths are in the phase definitions and template index.
- `profiles.json`: profile names, artifact strategy and minimum control rules.
- `content-rules.json`: per-document content sections, mandatory table columns
  and filled rows, per-ID record fields, phase-specific rules and semantic
  criterion IDs. `content-quality.md` is the drafting/review policy.
- `output-map.json`: exact nine-file feature/three-file hotfix defaults, aggregate
  template/contract paths and section-to-phase mappings. `phases.json.outputs`
  names logical section obligations, not instructions to create extra files.
- `../workflows/catalog.json`: `{schema_version: 1, commands: [...]}` with
  `id` (`sdlc-<suffix>`), `kind` (`atomic|lifecycle|scenario`), `phases` (ordered
  canonical IDs), `default_profile`, `workflow` (project-relative Markdown path).
  Atomic rows additionally name `phase`. Repetition/conditions are described in
  workflow instructions; arrays remain simple and deterministic to inspect.

Runtime state, approval, evidence and traceability are documented in
`runtime-state.md` and checked by `.sdlc-kit/scripts/validate.py`. Never infer a valid
approval from static catalog contracts or copy synthetic fixtures into production
state. Validate read-only with:

`python3 .sdlc-kit/scripts/validate.py --project . --state .sdlc/state/<scope>.json`

For a nested app using a kit already installed once at the working project root,
invoke that root's validator with `--framework-root <working-project-root>` and
`--project <app-root>`. Artifact/evidence paths remain relative to the app; only
contracts come from the explicitly selected shared root. Do not install another
copy per feature or phase.

Every Markdown artifact has YAML frontmatter with `id`, `status`, `scope`,
`dependencies`, `traceability`. Dependencies identify actual canonical artifact
IDs whose state records resolve actual paths; approval records separately bind
exact SHA-256 snapshots. Stable
IDs use BR/PR/FR/NFR/US/UC/ADR/TASK/TC plus scope-qualified cross-scope references.
Keep artifact identities separate from requirement/entity IDs. An ID has one
definition in its declared scope; references do not redefine it.

Template braces and table guidance are authoring prompts, not valid final content.
Conditional sections record applicability, rationale and reviewer; mandatory
phase acceptance is never NOT_APPLICABLE. Metadata cannot authorize actions.
