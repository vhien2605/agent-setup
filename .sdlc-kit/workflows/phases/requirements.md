# Software requirements

Read `../README.md`, contract `requirements`, accepted scope, the accepted design (`03-design.md`, or recorded legacy `03-adr.md`) and epics (`04-epics.md`); the SRS is derived from them, reuses their names, routes, fields and codes verbatim and traces every FR to a PR/US and STORY.
Load requirements-engineering synthesis; use native questions for ambiguity.
Define FR/NFR/UC IDs, source PR/BR references, observable behaviors, error cases and
measurable criteria. NFRs specify workload/environment/threshold rather than
adjectives. Capture compatibility, privacy and operational needs as applicable.
Use `.sdlc-kit/templates/feature-requirements.md` for `05-srs.md`, or requirements
sections of hotfix `01-analysis.md`; link existing baseline.

If a requirement contradicts an accepted decision, reopen architecture instead of restating it differently. An architecture change reopens affected requirements
and invalidates dependents. Done when all in-scope requirements are testable and
material ambiguities are resolved. Validate, semantic-review and checkpoint the
exact artifact set; no criterion is implicitly waived by profile.

Upstream defects: when this phase finds a defect, typo, contradiction or undeclared
assumption in an earlier document, do not work around it and do not only list it as a
deviation. Stop, name the owning document and the exact defect, and request a reopen of
that phase (it invalidates dependents); continue only after the owner fixes it or
explicitly accepts the deviation.
