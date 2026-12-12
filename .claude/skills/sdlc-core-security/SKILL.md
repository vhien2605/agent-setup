---
name: sdlc-core-security
description: Threat-model trust boundaries and verify security, privacy, supply-chain and LLM/tool controls for scoped SDLC changes.
---

# Security

**Inputs:** accepted scope/NFRs, data flows/assets, diff, dependencies and policy.
Load governance and [threat-model procedure](../../../.sdlc-kit/references/security.md).

## Procedure
1. Map trust boundaries and assets; apply STRIDE and write abuse cases beside use cases.
2. Inspect auth/authz, injection, SSRF, input/upload limits, sessions, secrets,
   privacy, rate limits and destructive derived-path ownership.
3. Review install scripts/dependency provenance and LLM outputs/tool inputs as
   untrusted data. Installation or privileged probing requires scoped approval.
4. Execute approved scanners and abuse tests; distinguish tool findings from
   semantic review. Remediate blockers through accepted scoped work and rerun.

**Rules:** Redact secrets; no exfiltration, surprise production probes or
accepted-risk waiver of mandatory controls.
**Outputs/validation:** Threat model, findings with locations/severity/remediation,
real evidence and unresolved risks; mandatory failures block phase acceptance.
