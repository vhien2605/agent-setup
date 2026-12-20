# Interfaces and editable contracts

Read `../README.md`, contract `interfaces`, accepted design and
`sdlc-core-interface-design`. Inventory changed HTTP/event/module/data boundaries.
Specify operations/messages, schemas, authorization, errors, idempotency,
pagination, versioning and compatibility as applicable. Place actual editable
OpenAPI/AsyncAPI or stack-native contracts under scope `contracts/` only when
needed; validate with trusted stack tooling. Index/interface sections live in
`03-design.md` (or recorded legacy `03-adr.md`) or `05-srs.md` (hotfix `01-analysis.md`), not a new index file.
Include actual contract files in the checkpoint using `openapi-yaml`,
`asyncapi-yaml`, `structured-json` or `file` contracts as appropriate.

If no interface changes, produce an explicit applicability assessment and
checkpoint it; optional API payloads may be N/A, phase acceptance may not.
Done when consumers can implement against documented guarantees or the actual
reviewed N/A rationale. Validate and checkpoint all applicable outputs.
