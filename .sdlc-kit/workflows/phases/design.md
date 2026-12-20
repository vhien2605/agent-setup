# Detailed design

Read `../README.md`, contract `design`, accepted SRS/architecture and
architecture-design. Translate boundaries into concrete responsibilities, data
models, state transitions, interactions, errors, concurrency and compatibility.
Update LLD/ERD/sequence sections in `03-design.md` (or recorded legacy `03-adr.md`) or `05-srs.md` per the output map;
hotfix uses `01-analysis.md`. Prefer inline diagrams; separate sources are
conditional on actual need. Each diagram has purpose and text explanation.
Load frontend/migration/interface procedures only for applicable changes.

Done when each affected requirement has a plausible implementation path, failure
behavior and test seam without freezing incidental code layout. Record deviations
and reopen upstream decisions rather than silently diverging. Validate and
checkpoint LLD plus all applicable diagram/data-model files.
