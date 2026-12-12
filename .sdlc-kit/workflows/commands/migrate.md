# /sdlc-migrate
Purpose: migrate interfaces/data/platform safely with explicit reversibility.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute shared protocol and migrate catalog phases. Investigation assesses data,
consumers, compatibility and impact; architecture records ADR/trade-offs; design
includes migration/rehearsal/rollback proposal. Planning sequences expand →
migrate → contract with safe checkpoints. Load `sdlc-core-migration` in these
affected phases and implementation/release, alongside each canonical skill.
Insert checkpointed requirements/interfaces if guarantees change. Require actual
rehearsal, data validation and rollback evidence where risk demands; no synthetic
success claims. Each phase/slice has native acceptance. Production migration needs
separate authorization. Complete only with fresh PASS/Accept.
