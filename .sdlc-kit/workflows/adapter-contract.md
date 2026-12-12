# Native adapter contract

Each public adapter supplies a purpose and canonical command reference. Resolve
remaining fields from these explicit references instead of copying procedures.

- **Arguments:** `<scope-or-artifact-path> [profile] [focus]`; ask missing scope
  with the native question tool. Defaults and phase sequence are in catalog.json.
- **Context and prerequisites:** start/resume in `.sdlc-kit/workflows/README.md`,
  current phase `inputs` in `.sdlc-kit/contracts/phases.json`, and actual accepted files.
- **Skills:** load `sdlc-governance`, then current phase `skills`;
  `conditional_skills` load only when applicable. These are `sdlc-core-*`, not
  public entry points. Composites read canonical phase files directly.
- **Outputs:** `.sdlc-kit/contracts/output-map.json` selects exact files/templates;
  `artifacts.json` validates chosen contracts. Feature default is nine Markdown
  files, hotfix three. Atomic updates only relevant sections; logical phase
  outputs never imply extra filenames.
- **Interaction:** `.sdlc-kit/gates/phase-gate.md` requires native Accept/Reject/Revise/
  Pause per actual phase artifact set; Review is inspect-and-reask, respecting
  runtime option limits. No response means BLOCKED.
- **Validation:** read-only
  `python3 .sdlc-kit/scripts/validate.py --project . --state .sdlc/state/<scope>.json`.
  Static pack: `python3 .sdlc-kit/scripts/validate.py --project . --framework`.
- **Completion:** all current mandatory checks PASS plus actual fresh Accept;
  atomic stops, composite advances only after each checkpoint. Refactor's safety
  envelope is in its canonical command file. Preserve state/history, revalidate
  dependencies and keep production authority separate. No recursive slash calls,
  fabricated approvals or implicit commits.
