# Project routing

- For SDLC work, load [sdlc-governance](.claude/skills/sdlc-governance/SKILL.md)
  before changing artifacts or resuming `.sdlc/state/`. Public `/sdlc-*` entry
  points select canonical workflows; `sdlc-core-*` skills supply engineering.
- Preserve existing `.agents/` and `.opencode/` skills, agents and configuration.
  Read applicable directory instructions before using their supplementary expertise.
- For `/sdlc-*` only, the accepted canonical phase artifacts and test-before-code
  policy govern. Legacy `.opencode/{spec,plan,doc}` conventions, post-code-only
  tester sequencing and chat-only review output remain for old agents, not SDLC
  commands. Do not create duplicate `doc/` files: default feature output is nine
  Markdown files, hotfix three; review/evidence belong in canonical sections.
  This scoping does not authorize edits to agent definitions or provider config.
- Every producing phase needs its own passing gate and real native-question
  acceptance of exact document artifact/dependency hashes; code, tests and config
  (contract `file`) are bound by fresh passing evidence, not by a hash-approval box. A composite does not defer this
  to one final approval. Missing interaction or evidence blocks progression.
- Ask native questions sparingly: only for material decisions or scoped authority,
  batched, with a recommended default; trivial choices use the default and are
  recorded as assumptions (see Question budget in `.sdlc-kit/workflows/README.md`).
  This never waives the per-phase Accept gate for documents. Use two kinds of box:
  an output-approval box only for documents, and ordinary decision questions (with
  concrete options) for coding choices; never ask to approve code by hash.
- Keep operations project-local and within explicit authority. Deployment, pushes,
  commits, destructive cleanup and dependency installation need scoped authority;
  no automatic reset, global linking or unrelated-work removal.
- Upstream reuse and deviations: [reference index](.sdlc-kit/references/README.md) and
  [third-party notices](THIRD_PARTY_NOTICES.md).
