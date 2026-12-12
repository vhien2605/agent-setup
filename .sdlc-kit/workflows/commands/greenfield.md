# /sdlc-greenfield
Purpose: establish a new project baseline and deliver accepted feature scope.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default comprehensive.
Execute `.sdlc-kit/workflows/README.md` and this row's ordered phase IDs in catalog.json:
setup phases → spec phases → plan phases → implementation slices → verification
→ code-review/security/performance → completion/release. These are references,
not calls to lifecycle commands. Load only the current canonical procedure.

Update shared baseline only where needed and use the nine-file feature output map;
keep initial domain
terminology shallow, revisiting after requirements. Every phase and implementation
slice has an exact native checkpoint. Conditional interfaces/specialist depth
require applicability assessment. Architecture may reopen requirements. Complete
only when all required phase snapshots remain fresh PASS/Accept, not on blanket
scenario approval. Production actions are separately authorized.
