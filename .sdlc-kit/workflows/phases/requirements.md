# Software requirements

Read `../README.md`, contract `requirements`, accepted scope and relevant ADRs.
Load requirements-engineering synthesis; use native questions for ambiguity.
Define FR/NFR/UC IDs, source PR/BR references, observable behaviors, error cases and
measurable criteria. NFRs specify workload/environment/threshold rather than
adjectives. Capture compatibility, privacy and operational needs as applicable.
Use `.sdlc-kit/templates/feature-requirements.md` for `03-srs.md`, or requirements
sections of hotfix `01-analysis.md`; link existing baseline.

If architecture determines a requirement, checkpoint a preliminary architecture
decision, then return here. An architecture change reopens affected requirements
and invalidates dependents. Done when all in-scope requirements are testable and
material ambiguities are resolved. Validate, semantic-review and checkpoint the
exact artifact set; no criterion is implicitly waived by profile.
