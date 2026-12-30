"""Optional code knowledge graph through GitNexus, off until the user turns it on.

`choose`, `enable` and `disable` record the project's choice in `.sdlc/settings.json`; `enable`
installs GitNexus for the current user when it is missing. `sync` re-indexes the project after
code changes; `query`, `context` and `impact` ask the graph. Once a sync has succeeded
(`.sdlc/code-graph.json` exists) code phases are gated on it. GitNexus is not bundled (PolyForm
Noncommercial license) and runs with `--index-only`, so it cannot rewrite AGENTS.md, CLAUDE.md
or skills.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

PACKAGE = "gitnexus@1.6.12"
LICENSE = ("GitNexus indexes the code so agents can search it and see what a change affects. "
           "It is optional; the kit works without it.\n"
           "License: PolyForm Noncommercial 1.0.0. Commercial use, such as work for a company, is "
           "not allowed without a separate license from its authors.\n"
           f"If missing, it is installed for your user only: npm i -g --prefix ~/.local {PACKAGE} "
           "(about 2 GB on disk).")
CHOOSE = ("Off until the user chooses. Ask once, naming the license, then run `python3 "
          ".sdlc-kit/scripts/code_graph.py enable --accept-license` or `... disable`; in a "
          "terminal, `... choose` asks directly. Until then search the source directly.")
HINT = ("GitNexus is enabled for this project but not installed on this machine. Run `python3 "
        ".sdlc-kit/scripts/code_graph.py enable --accept-license`, or `npm i -g --prefix ~/.local "
        f"{PACKAGE}`. Its license is noncommercial (PolyForm Noncommercial 1.0.0). "
        "Until then search the source directly.")
FIX = ("Keyword search (`query`) is off because the LadybugDB FTS extension is missing; "
       "`context` and `impact` still work. Repair with `gitnexus analyze <project> --repair-fts "
       "--index-only` (needs the extension download; if it fails, see `gitnexus doctor`).")
TIMEOUT = 600
STAMP = ".sdlc/code-graph.json"
SETTINGS = ".sdlc/settings.json"
CODE = {".py", ".js", ".jsx", ".mjs", ".ts", ".tsx", ".java", ".kt", ".go", ".rs", ".cs",
        ".rb", ".php", ".c", ".cc", ".cpp", ".h", ".hpp", ".swift"}
SKIP = {"node_modules", "target", "build", "dist", "out", "venv", "__pycache__", "coverage", "vendor"}
FILE_LIMIT = 1048576
MAX_FILES = 20000
MAX_LOOKUPS = 50
BATCH_SPECIAL = set('"%&|<>^\r\n')  # cmd.exe interprets these even in an argument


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


def load_settings(project: Path) -> dict[str, Any]:
    path = project / SETTINGS
    if path.is_symlink() or (project / ".sdlc").is_symlink():
        raise ValueError(f"{SETTINGS} must be a regular project file")
    if not path.exists():
        return {"schema_version": 1}
    value = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(value, dict) or value.get("schema_version") != 1
            or value.get("code_graph") not in (None, "enabled", "disabled")):
        raise ValueError(f"{SETTINGS} is malformed; code_graph must be enabled or disabled")
    return value


def choice(project: Path) -> str | None:
    """`enabled`, `disabled` or None. A project indexed before the choice existed is enabled."""
    chosen = load_settings(project).get("code_graph")
    if chosen is None and (project / STAMP).exists():
        return "enabled"
    return chosen


def save_choice(project: Path, value: str) -> None:
    settings = {**load_settings(project), "code_graph": value}
    folder = project / ".sdlc"
    folder.mkdir(exist_ok=True)
    temp = folder / ".settings.tmp"
    temp.write_text(json.dumps(settings, indent=1) + "\n", encoding="utf-8")
    os.replace(temp, project / SETTINGS)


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
    if stamp is None or choice(project) == "disabled":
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
    if stamp is None or choice(project) == "disabled":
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
    if configured:
        return shutil.which(configured)
    local = Path.home() / ".local"  # on Windows npm puts its launchers directly in the prefix
    return (shutil.which("gitnexus") or shutil.which(str(local / "bin/gitnexus"))
            or shutil.which(str(local / "gitnexus.cmd")))


def status(project: Path) -> dict[str, Any]:
    chosen = choice(project)
    if chosen == "disabled":
        return {"status": "DISABLED"}
    if chosen is None:
        return {"status": "UNDECIDED", "license": LICENSE, "next": CHOOSE}
    return {"status": "ENABLED", "installed": binary() is not None}


def enable(project: Path) -> dict[str, Any]:
    """Install GitNexus for this user if it is missing, then record the choice."""
    load_settings(project)
    if binary() is None:
        npm = shutil.which("npm")
        if npm is None:
            raise ValueError("npm is not available, so GitNexus cannot be installed")
        arguments = ["install", "--global", "--prefix", str(Path.home() / ".local"), PACKAGE]
        print("Running: npm " + " ".join(arguments), file=sys.stderr, flush=True)
        result = subprocess.run([npm, *arguments], stdout=sys.stderr, check=False)
        if result.returncode != 0 or binary() is None:
            raise ValueError("GitNexus was not installed; the choice is unchanged")
    save_choice(project, "enabled")
    return {"status": "ENABLED", "installed": True,
            "next": "python3 .sdlc-kit/scripts/code_graph.py sync"}


def interactive() -> bool:
    return sys.stdin.isatty() and sys.stdout.isatty() and not os.environ.get("CI")


def choose(project: Path) -> dict[str, Any]:
    """Ask the person at the terminal. No terminal or no answer leaves GitNexus off."""
    if not interactive():
        return status(project)
    print(f"{LICENSE}\nCurrent choice: {choice(project) or 'none'}")
    try:
        answer = input("Turn on GitNexus for this project? [y/N] ").strip().casefold()
    except (EOFError, KeyboardInterrupt):
        print()
        return status(project)
    if answer in ("y", "yes"):
        return enable(project)
    save_choice(project, "disabled")
    return {"status": "DISABLED"}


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
    parser.add_argument("action", choices=["sync", "query", "context", "impact",
                                           "status", "choose", "enable", "disable"])
    parser.add_argument("term", nargs="?")
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--accept-license", action="store_true",
                        help="enable: the user accepts PolyForm Noncommercial 1.0.0")
    args = parser.parse_args(argv)
    try:
        if not args.project.is_dir():
            raise ValueError("project directory does not exist")
        project = args.project.resolve()
        if args.action == "enable" and not args.accept_license:
            print(json.dumps({"status": "ERROR", "message": "Repeat with --accept-license once the "
                              "user accepts this license", "license": LICENSE}), file=sys.stderr)
            return 2
        if args.action == "disable":
            save_choice(project, "disabled")
        if args.action in ("status", "disable", "choose", "enable"):
            step = {"choose": choose, "enable": enable}.get(args.action, status)
            print(json.dumps(step(project)))
            return 0
        if choice(project) != "enabled":
            print(json.dumps(status(project)))
            return 0
        arguments = command(args.action, project, args.term)
        tool = binary()
        if tool is None:
            print(json.dumps({"status": "UNAVAILABLE", "hint": HINT}))
            return 0
        if tool.lower().endswith((".cmd", ".bat")) and BATCH_SPECIAL & set("".join(arguments)):
            raise ValueError("On Windows the search text and project path cannot contain "
                             "\" % & | < > ^ or a line break")
        searching = args.action == "query"
        result = subprocess.run([tool, *arguments], cwd=project, timeout=TIMEOUT, check=False,
                                stdout=subprocess.PIPE if searching else None,
                                text=True, encoding="utf-8", errors="replace")
        if searching:
            if isinstance(sys.stdout, io.TextIOWrapper):
                sys.stdout.reconfigure(encoding="utf-8")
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
