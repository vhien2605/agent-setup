# /sdlc-setup
Purpose: establish project context, constraints and baseline domain language.
Arguments: `<scope-or-artifact-path> [profile] [focus]`; default standard.
Execute the shared protocol and catalog phases onboarding → constraints → domain,
then the final agent-instructions step below.
Read each `.sdlc-kit/workflows/phases/<id>.md` and `.sdlc-kit/contracts/phases.json` contract
at its frontier. Domain is terminology-only until later requirements justify more.
Native checkpoint each phase separately; fresh PASS/Accept is required before the
next. Preserve existing agents/config.

## Final step: agent instructions
First settle the optional code graph with `python3 .sdlc-kit/scripts/code_graph.py status`.
On UNDECIDED ask once whether to turn GitNexus on, saying that its license (PolyForm
Noncommercial 1.0.0) forbids commercial use such as company work and that it takes about
2 GB. Yes: `python3 .sdlc-kit/scripts/code_graph.py enable --accept-license`, which installs
it for this user. No: `python3 .sdlc-kit/scripts/code_graph.py disable`. No answer leaves it
off. On DISABLED do not ask again. When it is enabled and the project already has code, run
`python3 .sdlc-kit/scripts/code_graph.py sync --project .`. Never leave its state unsaid; on
UNAVAILABLE or DEGRADED relay the hint or fix.
Not a canonical phase: no state entry, no extra contract. After domain is accepted run
`python3 .sdlc-kit/scripts/agent_rules.py sync --project .`. It writes a managed block into
`AGENTS.md` (detailed project context, constraints and commands, glossary, project
rules, SDLC operating rules) and `CLAUDE.md` (imports `@AGENTS.md`), derived only from
the accepted overview, constraints and glossary. Text outside the markers is never
touched; existing files are appended to, never replaced. Show the user both files
and ask one native Accept/Revise question for these instruction documents. Exit 5
(`EDITED`) means someone changed the block by hand: ask before using `--force`;
otherwise change the source document. Exit 4 means malformed markers or an unsafe
path: report it and stop. Keep them current afterwards (see Agent instructions in
`.sdlc-kit/workflows/README.md`). Complete after this step, suggest spec.
