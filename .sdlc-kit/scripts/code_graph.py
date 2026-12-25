"""Optional code knowledge graph through a locally installed GitNexus.

Once a sync has succeeded (`.sdlc/code-graph.json` exists) code phases are gated on it.
`sync` re-indexes the project after code changes; `query`, `context` and `impact` ask the
graph. GitNexus is never downloaded or bundled here (PolyForm Noncommercial license), and it
runs with `--index-only` so it cannot rewrite AGENTS.md, CLAUDE.md or skills.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

HINT = ("Optional: install with `npm i -g gitnexus@1.6.12`, or without root "
        "`npm i -g --prefix ~/.local gitnexus@1.6.12` (~/.local/bin must be on PATH). "
        "Its license is noncommercial (PolyForm Noncommercial 1.0.0). "
        "Until then search the source directly.")
FIX = ("Keyword search (`query`) is off because the LadybugDB FTS extension is missing; "
       "`context` and `impact` still work. Repair with `gitnexus analyze <project> --repair-fts "
       "--index-only` (needs the extension download; if it fails, see `gitnexus doctor`).")
TIMEOUT = 600
STAMP = ".sdlc/code-graph.json"
CODE = {".py", ".js", ".jsx", ".mjs", ".ts", ".tsx", ".java", ".kt", ".go", ".rs", ".cs",
        ".rb", ".php", ".c", ".cc", ".cpp", ".h", ".hpp", ".swift"}
SKIP = {"node_modules", "target", "build", "dist", "out", "venv", "__pycache__", "coverage", "vendor"}
FILE_LIMIT = 1048576
MAX_FILES = 20000
MAX_LOOKUPS = 50


def tracked(relative: str) -> bool:
    """Source files the gate cares about, judged from the path alone."""
    *folders, name = relative.split("/")
    return (Path(name).suffix in CODE
            and not any(f.startswith(".") or f in SKIP for f in folders))


def fingerprints(project: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for current, directories, names in os.walk(project, followlinks=False):
        directories[:] = sorted(d for d in directories
                                if not d.startswith(".") and d not in SKIP)
        for name in sorted(names):
            path = Path(current) / name
            if (path.suffix in CODE and not path.is_symlink() and path.is_file()
                    and path.stat().st_size <= FILE_LIMIT):
                result[path.relative_to(project).as_posix()] = hashlib.sha256(
                    path.read_bytes()).hexdigest()
            if len(result) >= MAX_FILES:
                return result
    return result


def load_stamp(project: Path) -> dict[str, Any] | None:
    """None means the project never had a graph, so nothing is gated."""
    path = project / STAMP
    if not path.exists() and not path.is_symlink():
        return None
    if path.is_symlink() or (project / ".sdlc").is_symlink():
        raise ValueError(f"{STAMP} must be a regular project file")
    value = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(value, dict) or not isinstance(value.get("synced"), dict)
            or not isinstance(value.get("lookups"), list)):
        raise ValueError(f"{STAMP} is malformed")
    return value


def save_stamp(project: Path, stamp: dict[str, Any]) -> None:
    folder = project / ".sdlc"
    if folder.is_symlink() or (project / STAMP).is_symlink():
        raise ValueError(f"{STAMP} must be a regular project file")
    folder.mkdir(exist_ok=True)
    temp = folder / ".code-graph.tmp"
    temp.write_text(json.dumps(stamp, indent=1) + "\n", encoding="utf-8")
    os.replace(temp, project / STAMP)


def record(project: Path, action: str, term: str | None) -> None:
    stamp = load_stamp(project)
    if action == "sync":
        save_stamp(project, {"schema_version": 1, "synced": fingerprints(project),
                             "lookups": stamp["lookups"] if stamp else []})
    elif stamp:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        stamp["lookups"] = (stamp["lookups"] + [
            {"action": action, "term": str(term)[:200], "at": now}])[-MAX_LOOKUPS:]
        save_stamp(project, stamp)


def changed_since_sync(project: Path) -> list[str]:
    stamp = load_stamp(project)
    if stamp is None:
        return []
    current, synced = fingerprints(project), stamp["synced"]
    return sorted(p for p in current.keys() | synced.keys() if current.get(p) != synced.get(p))


def _time(value: str) -> datetime.datetime:
    moment = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
    return moment if moment.tzinfo else moment.replace(tzinfo=datetime.timezone.utc)


def gate(project: Path, state: dict[str, Any]) -> list[tuple[str, str]]:
    """Failures for an implementation/refactoring checkpoint that ignored the graph."""
    if state.get("phase") not in ("implementation", "refactoring"):
        return []
    stamp = load_stamp(project)
    if stamp is None:
        return []
    current = state.get("phase_artifacts") or [a["id"] for a in state["artifacts"]]
    outputs = [a for a in state["artifacts"] if a["id"] in current]
    code = [a["path"] for a in outputs if a["contract"] == "file" and tracked(a["path"])]
    if not code:
        return []
    failures = []
    for name in code:
        path = project / name
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        if stamp["synced"].get(name) != actual:
            failures.append(("stale-code-graph", f"{name}: run code_graph.py sync"))
    documents = {a["id"]: a["path"] for a in outputs if a["contract"] != "file"}
    digests = {i: hashlib.sha256((project / p).read_bytes()).hexdigest()
               for i, p in documents.items() if (project / p).is_file()}
    since = None
    for approval in state.get("approvals", []):
        same = (approval.get("phase") == state["phase"] and all(
            str(approval.get("artifacts", {}).get(i, "")).endswith(d) for i, d in digests.items()))
        if approval.get("decision") == "Accept" and not same:
            moment = _time(approval["timestamp"])
            since = moment if since is None or moment > since else since
    if not any(since is None or _time(item["at"]) > since for item in stamp["lookups"]):
        failures.append(("code-graph-not-consulted",
                         "no query/context/impact recorded for this slice"))
    return failures


def binary() -> str | None:
    configured = os.environ.get("SDLC_GITNEXUS")
    return shutil.which(configured or "gitnexus")


def keyword_search_missing(project: Path) -> bool:
    """What GitNexus recorded about its own index; unknown counts as present."""
    try:
        meta = json.loads((project / ".gitnexus/meta.json").read_text(encoding="utf-8"))
        return bool(meta["capabilities"]["fts"]["status"] == "unavailable")
    except (OSError, ValueError, KeyError, TypeError):
        return False


def searched_nothing(output: str) -> bool:
    """A query that warns about FTS and returns no match did not consult the graph."""
    try:
        answer = json.loads(output)
        return "FTS" in str(answer.get("warning", "")) and not any(
            answer.get(key) for key in ("processes", "process_symbols", "definitions"))
    except (ValueError, AttributeError):
        return False


def command(action: str, project: Path, term: str | None) -> list[str]:
    if action == "sync":
        args = ["analyze", str(project), "--index-only"]
        return args if (project / ".git").exists() else args + ["--skip-git"]
    if not term or term.startswith("-"):
        raise ValueError(f"{action} needs a search text or symbol name")
    return [action, term, "--repo", str(project)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["sync", "query", "context", "impact"])
    parser.add_argument("term", nargs="?")
    parser.add_argument("--project", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        if not args.project.is_dir():
            raise ValueError("project directory does not exist")
        project = args.project.resolve()
        arguments = command(args.action, project, args.term)
        tool = binary()
        if tool is None:
            print(json.dumps({"status": "UNAVAILABLE", "hint": HINT}))
            return 0
        searching = args.action == "query"
        result = subprocess.run([tool, *arguments], cwd=project, timeout=TIMEOUT, check=False,
                                stdout=subprocess.PIPE if searching else None, text=True)
        if searching:
            sys.stdout.write(result.stdout)
        if result.returncode != 0:
            raise ValueError(f"gitnexus exited with {result.returncode}")
        if searching and searched_nothing(result.stdout):
            print(json.dumps({"status": "DEGRADED", "recorded": False, "fix": FIX}),
                  file=sys.stderr)
            return 0
        record(project, args.action, args.term)
        if args.action == "sync":
            report = {"status": "UPDATED", "index": ".gitnexus/"}
            if keyword_search_missing(project):
                report = {**report, "status": "DEGRADED", "fix": FIX}
            print(json.dumps(report))
        return 0
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(json.dumps({"status": "ERROR", "message": str(error)}), file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
