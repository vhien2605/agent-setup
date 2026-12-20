# Investigation

Read `../README.md`, contract `investigation`, symptoms/context and
`sdlc-core-debugging`. Establish a tight red-capable reproduction loop, minimize,
rank falsifiable hypotheses and change one variable per experiment. Redact
secrets; preserve real logs and distinguish observations from interpretations.
Use analysis sections in `03-design.md` (or recorded legacy `03-adr.md`) or hotfix `01-analysis.md`;
`.sdlc-kit/templates/investigation.md` is section guidance, not another default file.

Identify affected scope, confidence, root cause or explicit inconclusiveness,
bounded next experiment, and containment/remediation **proposals**. Production
containment, data edits or deployment need separate authorization. Investigation
does not silently become implementation. Done when evidence supports the stated
confidence and next decision. Validate and checkpoint, even when inconclusive;
dependent repair remains blocked until its inputs are sufficient.
