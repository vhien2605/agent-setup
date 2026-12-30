"""Generate and keep current the sdlc-kit blocks of a project's AGENTS.md and CLAUDE.md.

The blocks are derived only from the project's accepted setup documents (overview,
constraints, glossary) plus the fixed SDLC operating rules. Text outside the markers
is never touched. Statuses: CURRENT, UPDATED, STALE, MISSING, EDITED.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any

START = "<!-- sdlc-kit:agent-rules:start sha256={digest} -->"
END = "<!-- sdlc-kit:agent-rules:end -->"
START_RE = re.compile(r"^<!-- sdlc-kit:agent-rules:start sha256=([0-9a-f]{64}) -->$", re.M)
END_RE = re.compile(r"^<!-- sdlc-kit:agent-rules:end -->$", re.M)
SOURCE_LIMIT = 262144
SECTION_CAP = 1200
CELL_CAP = 200
TABLE_CAP = 8000
PLACEHOLDER = re.compile(r"<[A-Za-z][^<>|]*>")
OVERVIEW = ["docs/project/overview.md", "docs/project/context.md"]
CONSTRAINTS = ["CONSTRAINTS.md", "docs/project/constraints.md"]
GLOSSARY = ["GLOSSARY.md", "docs/project/glossary.md", "docs/project/domain.md"]
OVERVIEW_SECTIONS = ("purpose", "repository evidence", "stack", "entry", "scope and boundaries",
                     "boundar")
EXIT = {"CURRENT": 0, "UPDATED": 0, "STALE": 3, "MISSING": 3, "EDITED": 5}


class RulesError(Exception):
    def __init__(self, code: str, exit_code: int, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.exit_code = exit_code


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _read_source(root: Path, candidates: list[str]) -> tuple[str, str] | None:
    for name in candidates:
        path = root / name
        if path.is_symlink():
            raise RulesError("UNSAFE_PATH", 4, f"{name} is a symlink")
        if path.is_file():
            if path.stat().st_size > SOURCE_LIMIT:
                raise RulesError("INVALID_INPUT", 4, f"{name} exceeds {SOURCE_LIMIT} bytes")
            try:
                return name, path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                raise RulesError("INVALID_INPUT", 4, f"{name} is not readable UTF-8") from None
    return None


def _sections(text: str) -> list[tuple[str, str]]:
    result: list[tuple[str, str]] = []
    heading: str | None = None
    lines: list[str] = []
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        match = None if fenced else re.match(r"^#{2,3}\s+(.*?)\s*#*\s*$", line)
        if match:
            if heading is not None:
                result.append((heading, "\n".join(lines).strip()))
            heading, lines = match.group(1), []
        elif heading is not None:
            lines.append(line)
    if heading is not None:
        result.append((heading, "\n".join(lines).strip()))
    return result


def _cell(cell: str) -> str:
    cell = cell.strip()
    return cell if len(cell) <= CELL_CAP else cell[:CELL_CAP].rstrip() + "…"


def _row(line: str) -> str:
    if not line.strip().startswith("|"):
        return line
    return "| " + " | ".join(_cell(c) for c in line.strip().strip("|").split("|")) + " |"


def _clip(lines: list[str], cap: int = SECTION_CAP) -> str:
    """Keep whole lines up to a character cap and say when material was left out."""
    kept: list[str] = []
    size = 0
    for line in lines:
        line = _row(line)
        if size + len(line) > cap and kept:
            kept.append("- … more in the source document.")
            break
        kept.append(line)
        size += len(line) + 1
    return "\n".join(kept).strip()


def _placeholder(line: str) -> bool:
    """A template line still holding `<name>` guidance; comparisons such as `< 200ms` are content."""
    return "`" not in line and bool(PLACEHOLDER.search(line))


def _clean(body: str) -> str:
    kept = [line for line in body.splitlines() if not _placeholder(line)]
    has_table = any(line.strip().startswith("|") for line in kept)
    return _clip(kept, TABLE_CAP if has_table else SECTION_CAP)


def _rules(texts: list[str]) -> list[str]:
    found: list[str] = []
    for text in texts:
        for heading, body in _sections(text):
            if heading.casefold() == "agent rules":
                for line in body.splitlines():
                    if re.match(r"^\s*[-*]\s+\S", line) and line.strip() not in found:
                        found.append(line.strip())
    return found


def _table(body: str) -> list[str]:
    """Table lines only, with separator rows kept and a blank line between tables."""
    result: list[str] = []
    gap = False
    for line in body.splitlines():
        row = line.strip()
        if not row.startswith("|"):
            gap = True
        elif not _placeholder(row):
            if gap and result:
                result.append("")
            result.append(row)
            gap = False
    return result


def _sdlc_rules() -> str:
    return "\n".join([
        "## SDLC operating rules",
        "",
        "- For any `/sdlc-*` work, load the `sdlc-governance` skill "
        "(`.claude/skills/sdlc-governance/SKILL.md`) before changing artifacts or resuming `.sdlc/state/`.",
        "- At session start or resume run `python3 .sdlc-kit/scripts/context.py read <scope>`; "
        "at safe boundaries pipe a summary JSON to `python3 .sdlc-kit/scripts/context.py save <scope>`. "
        "STALE or invalid output blocks dependent actions until state is revalidated; with no snapshot, "
        "discover from state, approvals and `git status`. Snapshots are navigation, never approval.",
        "- Output documents (`docs/features/<scope>/`, `docs/project/`) are approved per phase through a "
        "native Accept/Reject/Revise question bound to the exact document hashes. Never fabricate an approval.",
        "- Code, tests, config and logs are bound by fresh passing evidence, not by an approval box. "
        "Never ask the user to approve code by hash.",
        "- Ask questions sparingly: only for material decisions or scoped authority, batched, with a "
        "recommended default. Use ordinary decision questions with concrete options for coding choices; "
        "record trivial choices as assumptions.",
        "- Code graph (when `python3 .sdlc-kit/scripts/code_graph.py status` says ENABLED): before writing or changing "
        "code you MUST read the graph with `python3 .sdlc-kit/scripts/code_graph.py query <concept>` or "
        "`context <symbol>`, and run `python3 .sdlc-kit/scripts/code_graph.py impact <symbol>` before changing "
        "an existing symbol. After changing code you MUST run `python3 .sdlc-kit/scripts/code_graph.py sync`. "
        "The implementation and refactoring gates fail otherwise. The graph is navigation: no callers found "
        "does not mean unused, so confirm in the source. State the graph status in every phase report: "
        "UPDATED, DEGRADED (keyword `query` is off; use `context`/`impact`), UNAVAILABLE (not installed; "
        "search the source), UNDECIDED (nobody chose yet) or DISABLED (the user said no: search the source and "
        "do not suggest it again).",
        "- In a git project, before writing code you MUST be on a task branch: "
        "`python3 .sdlc-kit/scripts/git_branch.py start <scope> --type feat|fix|hotfix|refactor|perf|chore|docs|test`. "
        "Never build on the default branch or a detached HEAD. After the slice's tests and build pass, commit on that "
        "branch and run `python3 .sdlc-kit/scripts/git_branch.py push`. Merge only after `/sdlc-test` passed and the "
        "user says OK, with "
        "`python3 .sdlc-kit/scripts/git_branch.py merge --user-approved`. Never force-push. Without git, "
        "work directly.",
        "- Test enough to trust the change, then stop. While building run only the unit and integration tests that "
        "cover the code just added or changed, plus the build or compile with typecheck. Never run the whole suite, "
        "E2E or load tests there, not after the last slice and not in the background. `/sdlc-test` runs all unit "
        "and integration tests once. Do not repeat a passing command on unchanged code.",
        "- E2E (Playwright for a web UI) and load tests are the user's choice: `/sdlc-test` takes it from the prompt "
        "or asks one multi-select question with estimated times. What the user did not choose must not run in any "
        "phase, and no answer means not chosen. E2E covers only the main flows of the user stories the change "
        "touches. A type left out does not block, but report it as not measured, never as passed.",
        "- Cover the main path, the error path and the edge cases that matter. Race tests only for contended "
        "writes. "
        "No mutation testing unless the user asks.",
        "- Lean is not a lower bar. Before PASS: every in-scope criterion has a passing test or a real manual "
        "result, no test is skipped or weakened, integration tests cover how the parts work together, and "
        "authorization, money, contended writes and data migration have their own tests. Any other required "
        "check that did not run is a gap to report.",
        "- When a scope is finished, close it with `python3 .sdlc-kit/scripts/scope.py close <scope>` after the "
        "user agrees, so later work does not turn it red; do not change a closed scope before the user agrees "
        "to reopen it. When an accepted change to the overview, constraints or glossary leaves other scopes "
        "unaffected, record one `scope.py amend` decision. Never copy one answer into other phases' approvals.",
        "- Write the failing test first, then the code. Do not skip or delete assertions to reach green.",
        "- Never hand-edit `.sdlc/state/`, `.sdlc/approvals/` or `.sdlc/evidence/`. Validate with "
        "`python3 .sdlc-kit/scripts/validate.py --project . --state .sdlc/state/<scope>.json`.",
        "- Committing and pushing the task branch is part of the build flow. Merging, any other push, "
        "deployments, destructive cleanup and dependency installs need explicit authority.",
        "- Keep `AGENTS.md` and `CLAUDE.md` current: after a phase changes the overview, constraints or "
        "glossary, run `python3 .sdlc-kit/scripts/agent_rules.py check` and, if STALE, "
        "`python3 .sdlc-kit/scripts/agent_rules.py sync`. Edit the source documents, not this block.",
    ])


def build_agents_body(root: Path) -> str:
    parts = [
        "# Project instructions (managed by sdlc-kit)",
        "",
        "This block is generated from accepted project documents. Do not edit it by hand: change the "
        "source document, then run `python3 .sdlc-kit/scripts/agent_rules.py sync`.",
        "",
    ]
    sources: dict[str, tuple[str, str] | None] = {}
    for key, names in (("overview", OVERVIEW), ("constraints", CONSTRAINTS), ("glossary", GLOSSARY)):
        sources[key] = _read_source(root, names)
    texts = [s[1] for s in sources.values() if s]

    parts += ["## Project context", ""]
    if sources["overview"]:
        name, text = sources["overview"]
        parts.append(f"Source: `{name}`")
        parts.append("")
        for heading, body in _sections(text):
            if heading.casefold() != "agent rules" and heading.casefold().startswith(OVERVIEW_SECTIONS):
                cleaned = _clean(body)
                if cleaned:
                    parts += [f"### {heading}", "", cleaned, ""]
    else:
        parts += ["Project context is not yet established. Run `/sdlc-setup` to create "
                  "`docs/project/overview.md`.", ""]

    parts += ["## Constraints and quality floor", ""]
    if sources["constraints"]:
        cname, ctext = sources["constraints"]
        parts += [f"Source: `{cname}`", ""]
        by_title = dict((h.casefold(), b) for h, b in _sections(ctext))
        for title in ("constraints and quality floor", "commands and negative controls",
                      "conflicts and exceptions"):
            section = by_title.get(title)
            if section:
                rows = _table(section)
                content = _clip(rows, TABLE_CAP) if rows else _clean(section)
                if content:
                    parts += [f"### {title.capitalize()}", "", content, ""]
    else:
        parts += ["Constraints are not yet established. Run `/sdlc-constraints` or `/sdlc-setup`.", ""]

    parts += ["## Domain language", ""]
    if sources["glossary"]:
        gname, gtext = sources["glossary"]
        parts += [f"Source: `{gname}`", ""]
        pick = [b for h, b in _sections(gtext) if h.casefold().startswith(("ubiquitous", "glossary", "terms"))]
        rows = _table("\n".join(pick) if pick else gtext)
        parts += ([_clip(rows, TABLE_CAP)] if rows else ["No terms recorded yet."]) + [""]
    else:
        parts += ["Domain language is not yet established. Run `/sdlc-domain` or `/sdlc-setup`.", ""]

    rules = _rules(texts)
    parts += ["## Project rules", ""]
    parts += (rules if rules else ["No project-specific rules recorded. Add bullets under an "
                                   "`## Agent rules` heading in the overview or constraints document."])
    parts += ["", _sdlc_rules(), "", "## Where things live", "",
              "- `docs/project/` shared overview and baseline documents.",
              "- `docs/features/<scope>/` feature output, `docs/hotfixes/<scope>/` hotfix output.",
              "- `.sdlc/` governance state, approvals, evidence and context snapshots.",
              "- `.sdlc-kit/` the installed workflow kit (do not edit for project-specific rules)."]
    return "\n".join(parts).rstrip() + "\n"


def build_claude_body() -> str:
    return "\n".join([
        "# Claude Code (managed by sdlc-kit)",
        "",
        "@AGENTS.md",
        "",
        "`AGENTS.md` is the single source of project instructions. Put Claude-only notes "
        "outside this block.",
    ]) + "\n"


def _block(body: str) -> str:
    return f"{START.format(digest=_digest(body))}\n{body}{END}\n"


def _find(text: str, name: str) -> tuple[int, int, str] | None:
    starts, ends = list(START_RE.finditer(text)), list(END_RE.finditer(text))
    if not starts and not ends:
        if "sdlc-kit:agent-rules" in text:
            raise RulesError("INVALID_MARKERS", 4, f"{name} has malformed sdlc-kit markers")
        return None
    if len(starts) != 1 or len(ends) != 1 or ends[0].start() < starts[0].end():
        raise RulesError("INVALID_MARKERS", 4, f"{name} has malformed sdlc-kit markers")
    return starts[0].start(), ends[0].end() + (1 if text[ends[0].end():ends[0].end() + 1] == "\n" else 0), \
        starts[0].group(1)


def _target(root: Path, name: str) -> Path:
    path = root / name
    if path.is_symlink():
        raise RulesError("UNSAFE_PATH", 4, f"{name} is a symlink")
    if path.exists() and not path.is_file():
        raise RulesError("UNSAFE_PATH", 4, f"{name} is not a regular file")
    return path


def _inspect(root: Path, name: str, body: str) -> tuple[str, str, Path]:
    """Return (status, existing_text, path) without writing."""
    path = _target(root, name)
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    if not existing:
        return "MISSING", existing, path
    found = _find(existing, name)
    if found is None:
        return "MISSING", existing, path
    start, end, recorded = found
    current = existing[start:end]
    inner = current.split("\n", 1)[1].rsplit(END, 1)[0]
    if _digest(inner) != recorded:
        return "EDITED", existing, path
    return ("CURRENT" if recorded == _digest(body) else "STALE"), existing, path


def _write(path: Path, text: str) -> None:
    newline = "\r\n" if path.exists() and b"\r\n" in path.read_bytes() else "\n"  # keep the file's own
    handle, temp = tempfile.mkstemp(dir=path.parent, prefix=".agent-rules-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline=newline) as stream:
            stream.write(text)
        if path.exists():
            os.chmod(temp, path.stat().st_mode & 0o777)
        else:
            os.chmod(temp, 0o644)
        os.replace(temp, path)
    except BaseException:
        if os.path.exists(temp):
            os.unlink(temp)
        raise


def _merge(existing: str, name: str, body: str) -> str:
    block = _block(body)
    found = _find(existing, name) if existing else None
    if found is None:
        prefix = existing if not existing or existing.endswith("\n") else existing + "\n"
        return prefix + ("\n" if prefix else "") + block
    return existing[:found[0]] + block + existing[found[1]:]


def run(root: Path, action: str, force: bool = False) -> dict[str, Any]:
    if not root.is_dir():
        raise RulesError("INVALID_INPUT", 4, "project directory does not exist")
    bodies = {"AGENTS.md": build_agents_body(root), "CLAUDE.md": build_claude_body()}
    inspected = {name: _inspect(root, name, body) for name, body in bodies.items()}
    statuses = {name: item[0] for name, item in inspected.items()}
    if action == "check":
        order = ["EDITED", "STALE", "MISSING", "CURRENT"]
        overall = next(s for s in order if s in statuses.values())
        return {"status": overall, "files": statuses}
    edited = [name for name, status in statuses.items() if status == "EDITED"]
    if edited and not force:
        raise RulesError("EDITED", 5, f"{', '.join(edited)} block was edited by hand; "
                                      "change the source documents or pass --force")
    changed = []
    for name, body in bodies.items():
        status, existing, path = inspected[name]
        if status == "CURRENT":
            continue
        if status == "EDITED" and not force:
            continue
        _write(path, _merge(existing, name, body))
        changed.append(name)
    return {"status": "UPDATED" if changed else "CURRENT", "files": statuses, "written": changed}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["sync", "check"])
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--force", action="store_true", help="overwrite a hand-edited managed block")
    args = parser.parse_args(argv)
    try:
        result = run(args.project, args.action, args.force)
        print(json.dumps(result))
        return EXIT[str(result["status"])]
    except RulesError as exc:
        print(json.dumps({"status": "ERROR", "code": exc.code, "message": str(exc)}), file=sys.stderr)
        return exc.exit_code
    except (OSError, UnicodeError) as exc:
        print(json.dumps({"status": "ERROR", "code": "IO_ERROR", "message": str(exc)}), file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
