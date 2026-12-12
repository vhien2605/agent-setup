---
name: sdlc-greenfield
description: Run a comprehensive new-project lifecycle with per-phase acceptance.
disable-model-invocation: true
argument-hint: "<scope-or-artifact-path> [profile] [focus]"
---
Purpose/workflow: execute `sdlc/workflows/commands/greenfield.md` for `$ARGUMENTS`.
Read `sdlc/workflows/adapter-contract.md` for arguments, context, prerequisites,
skills, outputs, interaction, validation and completion. Follow the shared
`sdlc/workflows/README.md`; load `sdlc-governance`, then phase-contract core skills.
Use `sdlc/contracts/output-map.json` and `sdlc/gates/phase-gate.md`.
Every phase requires actual native Accept/Reject/Revise; no recursive slash calls.
