---
id: "<scope>:test-design"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Test design

## Purpose
`06-testcases.md` specifies cases and independent expected outcomes before code.
Planned automation is not an execution result.

## Strategy and test seams
Explain public behavioral seams, test levels, fixtures and state/time control,
independent oracle sources and environment constraints. Explain each mock/fake at
an actual boundary; do not couple tests to private implementation details.

## Test cases
Repeat for every actual TC, linking source requirements and stories.

### TC-001 — <behavior under test>
- Requirements: <FR/NFR/US IDs>
- Priority: <risk-based priority and reason>
- Type: <positive/negative/boundary/state/security/compatibility/a11y/performance>
- Preconditions: <starting state, permissions and dependencies>
- Data: <concrete normal/invalid/boundary values; synthetic data only>
- Steps: <ordered actions with input and observation points>
- Expected result: <exact status/value/state/side-effect and denied behaviors>
- Oracle: <independent requirement, known value or reference; not implementation output>
- Automation: <planned test path/command or manual method and owner; actual execution pending>

## Boundary and failure analysis
| Boundary or failure | Expected behavior | TC | Oracle |
|---|---|---|---|
| <limit/state transition/error/race> | <result at below/equal/above or failure boundary> | <TC IDs> | <FR/NFR rule> |

Include relevant empty/missing/duplicate inputs, permission denial, retries,
expiry, cleanup and dependency failure. Explain irrelevant categories rather
than inventing cases for nonexistent integrations.

## Coverage and environments
| Environment | Prerequisites | Command or method | Limitations |
|---|---|---|---|
| <runtime/browser/data environment> | <versions, fixtures, tools> | <actual planned invocation or manual steps> | <known gaps and owner> |

Coverage targets come from accepted constraints, not an invented percentage.
An absent browser or scanner is a visible limitation, not a passing check.

## Coverage map
| Source path or seam | TC | Coverage gap |
|---|---|---|
| <intended file/module/endpoint from the design, not from existing code> | <case IDs> | <complete for scope or owned blocker> |

Derive targets from the SRS/design; test cases are never written from implementation code.

## Requirement traceability
| Requirement | US | TC | Coverage gap |
|---|---|---|---|
| <every FR/NFR> | <source story> | <case IDs> | <complete for scope or owned blocker> |

Machine links belong in project state. Human cases need data, steps and an oracle;
a row containing only TC→FR IDs does not constitute a test specification.

## Acceptance criteria
- <Every in-scope requirement has meaningful cases with independent expected results.>
- <Positive, negative and applicable boundary/state paths are addressed.>
- <Tooling, automation paths and remaining gaps are explicit; nothing is reported executed.>
