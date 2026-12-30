"""Opt-in Claude Code hooks: surface the newest context snapshot, nudge a save.

Read-only. It never writes, approves or runs a snapshot's next action, and it
never fails a session: every error path exits 0 without blocking.
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import re
import sys
from typing import Any

HERE = Path(__file__).resolve().parent
SCOPE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MAX_STATES = 50
MAX_TEXT = 4000
MAX_PATHS = 20
CHECK = ("not approval: before any dependent action rehash and revalidate with "
         "`python3 .sdlc-kit/scripts/validate.py --project . --state .sdlc/state/{scope}.json`.")


def _load(name: str) -> Any:
    spec = importlib.util.spec_from_file_location(f"sdlc_{name}", HERE / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rules_notice(project: Path) -> str:
    """Flag outdated AGENTS.md/CLAUDE.md blocks; the hook itself never rewrites them."""
    try:
        status = _load("agent_rules").run(project, "check")["status"]
    except Exception:
        return ""
    if status not in ("STALE", "EDITED"):
        return ""
    return (f" Project instructions (AGENTS.md/CLAUDE.md) are {status}: run "
            "`python3 .sdlc-kit/scripts/agent_rules.py sync`; if EDITED, ask the user first.")


def _scope(project: Path) -> str | None:
    states = project / ".sdlc/state"
    try:
        entries = [p for p in sorted(states.iterdir())[:MAX_STATES]
                   if p.suffix == ".json" and p.is_file() and not p.is_symlink()
                   and SCOPE.fullmatch(p.stem)
                   and not (project / ".sdlc/closed" / p.name).exists()]
    except OSError:
        return None
    if not entries:
        return None
    return max(entries, key=lambda p: p.stat().st_mtime_ns).stem


def _describe(module: Any, project: Path, scope: str) -> tuple[str, dict[str, Any] | None]:
    try:
        result = module.read_snapshot(project, scope)
    except module.ContextError as error:
        return error.code, {"code": error.code}
    except Exception as error:  # say so: a silent hook looks like a project without snapshots
        return "ERROR", {"code": type(error).__name__}
    return result["status"], result


def start_text(module: Any, project: Path, scope: str) -> str:
    status, result = _describe(module, project, scope)
    lead = f"SDLC scope `{scope}` session context: {status}. "
    if status == "CURRENT" and result:
        summary = result["snapshot"]["summary"]
        body = json.dumps(summary, ensure_ascii=False)[:MAX_TEXT]
        return (lead + f"Newest snapshot {result['snapshot_path']} matches the tracked files; it is "
                + CHECK.format(scope=scope) + f" Summary (navigation only): {body}")
    if status == "STALE" and result:
        changed = result["changed_paths"]
        more = f" and {len(changed) - MAX_PATHS} more" if len(changed) > MAX_PATHS else ""
        return (lead + f"Snapshot {result['snapshot_path']} is outdated; changed: "
                + ", ".join(changed[:MAX_PATHS]) + more + ". Treat it as a hint only; "
                + CHECK.format(scope=scope))
    if status == "MISSING":
        return (lead + "No snapshot exists. Use bounded canonical discovery (state, approvals, "
                "accepted artifacts, `git status`); do not infer completed work from history.")
    return lead + (f"Snapshot is unusable ({(result or {}).get('code', 'ERROR')}). Dependent actions "
                   "are blocked until handled; use bounded canonical discovery and revalidate.")


def stop_decision(module: Any, project: Path, scope: str) -> dict[str, str] | None:
    status, result = _describe(module, project, scope)
    state_path = f".sdlc/state/{scope}.json"
    needs_save = status == "MISSING" or (
        status == "STALE" and result and state_path in result.get("changed_paths", []))
    if not needs_save:
        return None
    return {"decision": "block", "reason": (
        f"Canonical state `{scope}` has no current context snapshot. Save progress at this safe "
        f"boundary: pipe a summary JSON to `python3 .sdlc-kit/scripts/context.py save {scope}`. "
        "This is a navigation note, not approval; if nothing needs saving, stop again.")}


def graph_decision(project: Path) -> dict[str, str] | None:
    try:
        changed = _load("code_graph").changed_since_sync(project)
    except Exception:
        return None
    if not changed:
        return None
    return {"decision": "block", "reason": (
        f"Code changed since the code graph was indexed ({', '.join(changed[:5])}). Run "
        "`python3 .sdlc-kit/scripts/code_graph.py sync` before stopping.")}


def main() -> int:
    try:
        event = json.loads(sys.stdin.buffer.read(65537))
        name = event.get("hook_event_name")
        project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
        scope = _scope(project)
        if name == "Stop" and not event.get("stop_hook_active"):
            graph = graph_decision(project)
            if graph:
                print(json.dumps(graph))
                return 0
        if scope is None or name not in ("SessionStart", "Stop"):
            return 0
        module = _load("context")
        if name == "SessionStart":
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                  "additionalContext": start_text(module, project, scope) + rules_notice(project)}}))
        elif not event.get("stop_hook_active"):
            decision = stop_decision(module, project, scope)
            if decision:
                print(json.dumps(decision))
    except Exception:  # a hook must never break the session
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
