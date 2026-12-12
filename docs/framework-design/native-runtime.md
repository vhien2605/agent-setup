# Native runtime evidence

Status: DRAFT — researched, not runtime smoke-tested.

## Inspected environment

- OpenCode CLI: `opencode v2.4.2`.
- Claude Code CLI: `2.1.341`.
- Python 3, Node, and Git are available.
- `/home/hvu6582/workflow` initially contains only `yeu-cau.md`.
- `git rev-parse --show-toplevel` fails: no repository/current branch exists.
- This session exposes native `question` with `questions[]`, each containing
  `question`, `header`, `options[{label,description}]`, and optional `multiple`.
  Free-form answers are supplied by the runtime. Dismissal is not acceptance.

## Source-of-truth references

Official pages retrieved during design research:

| Source | Verified behavior | Design consequence |
|---|---|---|
| [Agent Skills specification](https://agentskills.io/specification) | Directory with `SKILL.md`; YAML `name` and `description`; portable name matches directory, 1–64 lowercase alphanumeric/hyphen characters, no consecutive hyphens; description 1–1024 characters | Validate against the portable specification even where a runtime is more permissive |
| [OpenCode V2 skills](https://opencode.ai/docs/skills) | Project `.opencode/skills`, compatibility `.claude/skills` and `.agents/skills`; explicit `skills` config array; load via `skill` with exact `id` | Keep canonical project skills in `.claude/skills`, which both runtimes discover |
| [OpenCode V2 commands](https://opencode.ai/docs/commands) | `.opencode/commands/*.md`, plural directory; optional description frontmatter; `$ARGUMENTS`; nested paths use `/` separators | Thin prefixed command adapters; no V1 config fields or shell interpolation |
| [OpenCode V2 tools](https://opencode.ai/docs/tools) | `question` is interactive, cancellation cancels; `skill` loads by ID; native clients must support forms | Pause if question unavailable/cancelled; do not invent an approval API |
| [Claude Code skills](https://code.claude.com/docs/en/skills) | Project `.claude/skills/<name>/SKILL.md`; `/name`; symlinked skill folders supported; legacy `.claude/commands` works | Prefer skills for new Claude entry points; retain one canonical engineering body |
| [Claude Code tools](https://code.claude.com/docs/en/tools-reference#askuserquestion-tool-behavior) | `AskUserQuestion` multiple choice and Other; timeout can allow model judgment without a human response | An unattended timeout is BLOCKED, never an inferred Accept |
| [Claude plugin manifest](https://code.claude.com/docs/en/plugins-reference) | Optional `.claude-plugin/plugin.json`; components at plugin root; relative component paths contained in root and starting `./`; native `claude plugin validate` | A skill pack need not invent a plugin manifest; project integration is sufficient |

## Proposed packaging

```text
.claude/skills/
  sdlc-governance/SKILL.md        # shared approval and phase protocol
  sdlc-<engineering-skill>/      # selected pinned upstream skills
  sdlc-<command>/SKILL.md        # thin Claude entry points
.opencode/commands/
  sdlc-<command>.md              # thin OpenCode entry points
sdlc/
  workflows/phases/
  workflows/scenarios/
  templates/
  contracts/
  gates/
  references/
  scripts/
AGENTS.md
CLAUDE.md                       # short pointer to AGENTS.md
```

Both adapters route by canonical workflow ID; they do not recursively execute
slash commands. Each adapter specifies purpose, argument contract, context,
prerequisites, skills, workflow, outputs, checkpoints, validation, and completion
by explicit references to the same canonical definition.

Use `sdlc-` on all public commands and project-owned skill IDs. The requested
unprefixed names are conceptual aliases in documentation, not installed overrides:
`/sdlc-implement`, `/sdlc-code-review`, and `/sdlc-ship` avoid the existing
`implement` skill, bundled review/debug/ship commands, and runtime built-ins.
Claude reserves some ship/steward short names; prefixed names avoid this.

Upstream skills need provenance-preserving namespace adapters if their native IDs
collide. Keep substantive upstream bodies unchanged where possible; record any
frontmatter/name/path changes in the provenance manifest.

No custom executable OpenCode plugin or Claude hook is proposed initially:
the native prompt/skill mechanisms already perform execution. A gate validator
can deterministically reject invalid artifacts and approval snapshots when
invoked, but cannot stop arbitrary user/model filesystem edits or authenticate
human approval. Claiming otherwise would be misleading.

## Native tool contract policy

- OpenCode: call `question` using the runtime's advertised schema.
- Claude Code: call `AskUserQuestion` using its advertised schema; the retrieved
  behavior reference confirms the tool but is not a full JSON input schema.
  Do not hard-code an unverified universal payload.
- Offer Accept, Reject, Revise (and optionally Review, Pause).
- Identify exact paths and SHA-256 snapshots before presenting acceptance.
- Record actual response and tool-call/transcript reference when available.
- A timeout, cancellation, tool error, silence, or unavailable tool records no
  approval and leaves the checkpoint BLOCKED.
- Permission prompts/ExitPlanMode are not substitutes for artifact acceptance.

## Verification boundary

The version checks above are real executed checks. Documentation fetches confirm
published conventions, not successful project discovery. No framework has been
implemented, loaded, or exercised yet. After design approval, test actual skill
discovery and command discovery on these installed versions where available;
separate deterministic fixtures from interactive runtime evidence.

No Git initialization or commit has been performed in the parent folder. After
the user's destination update, the existing repository was cloned into
`/home/hvu6582/workflow/agent-setup`; its `main` baseline is
`bed552e633b051ba5262549b02c741f97d3e1729`. Existing `.agents/` and `.opencode/`
instructions/configuration/skills must be preserved. `gh auth status` reports
no authenticated GitHub hosts. Subsequently the user requested SSH; `origin` was
changed to `git@github.com:vhien2605/agent-setup.git`, and
`ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=yes -T git@github.com`
confirmed successful authentication as `vhien2605` (GitHub's expected exit 1 for no
shell access). Git-over-SSH does not require `gh` login. No push has occurred.
