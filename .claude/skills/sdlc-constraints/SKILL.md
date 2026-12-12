---
name: sdlc-constraints
description: Establish engineering constraints and quality floors.
disable-model-invocation: true
argument-hint: "<scope-or-artifact-path> [profile] [focus]"
---
Purpose/workflow: execute `sdlc/workflows/commands/constraints.md` for `$ARGUMENTS`.
Read `sdlc/workflows/adapter-contract.md` for arguments, context, prerequisites,
skills, outputs, interaction, validation and completion. Follow the shared
`sdlc/workflows/README.md`; load `sdlc-governance`, then phase-contract core skills.
Use `sdlc/contracts/output-map.json` and `sdlc/gates/phase-gate.md`.
Every phase requires actual native Accept/Reject/Revise; no recursive slash calls.
