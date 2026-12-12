# Verification design

Status: DRAFT. These are planned checks, not claimed test results.

## Test-first seams

After design acceptance, load `tdd` before implementing deterministic validators.
Use fixtures in temporary project roots, not production state. Agree these seams
as part of design approval:

| Seam | First failing cases | Positive behavior |
|---|---|---|
| Portable skill metadata | Missing/invalid YAML, name mismatch, invalid name, oversized/empty description | Every selected/adapted skill conforms to Agent Skills specification |
| Native adapters | Missing workflow/skill, unsupported directory/config shape, accidental name collision | Both runtimes discover prefixed entry points |
| Artifact contracts | Missing file/section/metadata/criteria, placeholder content in required fields | Useful drafted artifact passes structural checks |
| References and IDs | Duplicate scoped IDs, dangling dependency, invalid qualified reference | References resolve to canonical facts |
| Traceability | Requirement without TC, missing TASK/code/result link, nonexistent code/test paths | In-scope requirements have verifiable mappings |
| Engineering evidence | Missing build/test evidence, nonzero exit, stale revision/digest | Evidence records actual commands/results and tested content |
| Approval integrity | Missing/Reject/Revise/Pause response, wrong artifact set, edited artifact | Exact accepted snapshots only |
| Dependencies | Changed upstream, cycle, unknown dependency, accepted downstream with stale inputs | Transitive freshness validated, no infinite recursion |
| Resume | Corrupt/partial state, unknown phase, changed accepted snapshots | Resume only valid accepted outputs; unresolved checkpoint blocks |
| Path safety | `..`, absolute/external path, symlink escape, shell payload in metadata | Project-contained files; metadata never executed |
| Gate outcomes | Accepted but failed mandatory checks, blanket N/A | PASS requires all mandatory categories; justified conditional N/A only |

## Scenario fixtures and interactive checks

| Scenario | Artifact scope | Required control checks |
|---|---|---|
| Greenfield | New baseline, domain/ADR/spec/design/TC/tasks | Missing discovery acceptance blocks requirements; architecture can reopen SRS |
| Existing project feature | Existing accepted baseline + feature delta | Baseline not duplicated; changed baseline invalidates affected feature outputs |
| Hotfix | Minimal combined delta and regression evidence | Reject blocks fix/release; Revise requires new acceptance; no broad redesign |
| Refactoring | Approved behavior boundary and characterization tests | Existing behavior preserved; verification required before completion |

For interactive checks, use real native questions and a human response. Record
runtime/version, invocation, files, tool response reference, result and limitation.
Fixture data marked `synthetic` is never evidence that a real user approved.
Do not spawn a real deploy, release push, or production incident action.

## Quality dimensions

1. **Structural:** deterministic files/schema/sections/IDs/links.
2. **Semantic:** engineer review for completeness, testability, trade-offs and
   contradictions. A heading alone cannot prove a good requirement.
3. **Engineering evidence:** commands actually executed, exit status, output/log,
   scope and tested revision/content. No passing results inferred from code.
4. **Human acceptance:** explicit native-tool response for identified snapshots.

Check full suite once at the end, targeted tests and typechecking regularly.
Python 3.14.4 is present; PyYAML is available; mypy is not currently installed.
Resolve the development-only typecheck tool after approval; do not silently equate
syntax compilation with typechecking.

## Design-output coverage

| Spec §19 output | Design evidence |
|---|---|
| 1–3: upstream inventories and consolidation | `upstream-capabilities.md` |
| 4: VSAF inventory | `vsaf-artifacts.md` |
| 5: unified catalog | `design.md` §3 plus upstream mapping |
| 6: atomic catalog | `design.md` §4 |
| 7: lifecycle catalog | `design.md` §5 |
| 8: scenario catalog | `design.md` §6 |
| 9: command-to-skill mapping | `design.md` §4 and upstream concrete skill mapping |
| 10: workflows | `design.md` §5–7, §9 |
| 11: phase I/O | `design.md` §7 |
| 12: artifact catalog | `design.md` §8 and VSAF inventory |
| 13: interaction/approval | `design.md` §9, `native-runtime.md` |
| 14: gates | `design.md` §7, §9 and this plan |
| 15: native structure | `native-runtime.md`, `design.md` §10 |
| 16: implementation plan | `design.md` §11 |

## Delivery honesty

The verification report separates: PASS, FAIL, BLOCKED, NOT_APPLICABLE and NOT_RUN
(test execution reporting only; NOT_RUN is not a quality gate success).
It names tests actually run and why others could not run. Validators invoked by
the agent provide deterministic checks, not hard enforcement over all native tool
actions. Approval JSON is inspectable state, not cryptographic proof of identity.
