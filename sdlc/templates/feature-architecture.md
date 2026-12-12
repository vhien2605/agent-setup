---
id: "<scope>:architecture"
status: DRAFT
scope: "<scope>"
dependencies: []
traceability: []
---
# Architecture and detailed design

## Purpose
Canonical feature decision/design home `03-adr.md`; detailed requirement-specific
design may instead live in `05-srs.md` with links, never duplicated.

## Ubiquitous language
Link shared glossary and state only affected context/ownership terminology.

## Context and boundaries
Show affected module, trust, data and consumer boundaries and accepted drivers.
For maintenance/incident intake, include impact, minimal reproduction, falsifiable
hypotheses, actual experiment logs and cause/confidence here before design work.

## Decisions and alternatives
Define ADR IDs, context, credible alternatives, choice, consequences, risks and
supersession links. Retain historical decisions. Avoid invented ADRs for routine work.

## Components and interfaces
Define responsibilities, public seams, protocol/error/auth/version guarantees and
actual executable contract paths only when those contracts are needed.

## Data and interactions
Describe model/invariants, ERD, sequence and state behavior inline. Create separate
diagram source only when actually useful and reference it from this section.

## Failure modes and compatibility
Describe concurrency, retries, partial failure, migration, rollback and consumers.

## Applicability
Record bounded N/A rationale and reviewer for conditional diagrams/contracts/ADRs.
The architecture/design/interface phase checkpoints remain mandatory.

## Acceptance criteria
- <Decisions satisfy accepted FR/NFR and affected consumers have explicit guarantees.>
- <Design accounts for failure/data behavior and current phase conclusions are fresh.>
