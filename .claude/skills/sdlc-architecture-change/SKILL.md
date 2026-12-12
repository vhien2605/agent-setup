---
name: sdlc-architecture-change
description: Assess and deliver a consequential architecture delta with explicit ADR history.
disable-model-invocation: true
argument-hint: "<scope-or-artifact-path> [profile] [focus]"
---
Purpose/workflow: execute `.sdlc-kit/workflows/commands/architecture-change.md` for `$ARGUMENTS`.
Read `.sdlc-kit/workflows/adapter-contract.md` for arguments, context, prerequisites,
skills, outputs, interaction, validation and completion. Follow the shared
`.sdlc-kit/workflows/README.md`; load `sdlc-governance`, then phase-contract core skills.
Use `.sdlc-kit/contracts/output-map.json` and `.sdlc-kit/gates/phase-gate.md`.
Every phase requires actual native Accept/Reject/Revise; no recursive slash calls.
