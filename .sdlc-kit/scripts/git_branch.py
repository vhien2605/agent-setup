"""Keep build work on a task branch in git projects; without git, work directly.

`check` reports whether the current branch fits; `start <scope> [--type feat]` creates or
switches to `<type>/<scope>`. It never commits, pushes, merges, stashes or deletes.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

TYPES = ("feat", "fix", "hotfix", "refactor", "perf", "chore", "docs", "test")
BRANCH = re.compile(rf"({'|'.join(TYPES)})/[A-Za-z0-9][A-Za-z0-9._/-]*")
SCOPE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
BY_WORKFLOW = {
    "sdlc-hotfix": ("fix", "hotfix"), "sdlc-incident": ("fix", "hotfix"),
    "sdlc-debug": ("fix", "hotfix"), "sdlc-refactor": ("refactor",),
    "sdlc-performance": ("perf", "fix"), "sdlc-feature": ("feat",), "sdlc-enhance": ("feat",),
    "sdlc-module": ("feat",), "sdlc-greenfield": ("feat",),
}


def _git(project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(project), *args], text=True,
                          capture_output=True, timeout=60, check=False)


def current_branch(project: Path) -> str | None:
    """None without git; an empty string for a detached HEAD."""
    try:
        inside = _git(project, "rev-parse", "--is-inside-work-tree")
    except FileNotFoundError:
        return None
    if inside.returncode != 0 or inside.stdout.strip() != "true":
        if any((folder / ".git").exists() for folder in (project.resolve(), *project.resolve().parents)):
            raise ValueError(f"git cannot read this repository: {inside.stderr.strip()}")
        return None
    return _git(project, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip()


def fits(branch: str, allowed: tuple[str, ...] = TYPES) -> bool:
    return bool(BRANCH.fullmatch(branch)) and branch.split("/", 1)[0] in allowed


def gate(project: Path, state: dict[str, Any]) -> list[tuple[str, str]]:
    """Failure for an implementation/refactoring checkpoint made off a task branch."""
    if state.get("phase") not in ("implementation", "refactoring"):
        return []
    branch = current_branch(project)
    if branch is None:
        return []
    allowed = BY_WORKFLOW.get(str(state.get("workflow")), TYPES)
    if any(str(a.get("path", "")).startswith("docs/hotfixes/") for a in state.get("artifacts", [])):
        allowed = ("fix", "hotfix")
    if fits(branch, allowed):
        return []
    return [("not-on-task-branch",
             f"on {branch or 'a detached HEAD'}; expected {', '.join(a + '/' for a in allowed)}<scope>: "
             "run git_branch.py start <scope> --type <type>")]


def start(project: Path, scope: str, kind: str) -> dict[str, str]:
    if not SCOPE.fullmatch(scope):
        raise ValueError("scope must be a lowercase slug such as payment-retry")
    before = current_branch(project)
    if before is None:
        return {"status": "NO_GIT"}
    target = f"{kind}/{scope}"
    if before == target:
        return {"status": "CURRENT", "branch": target}
    exists = _git(project, "show-ref", "--verify", "--quiet", f"refs/heads/{target}").returncode == 0
    switched = _git(project, "switch", target) if exists else _git(project, "switch", "-c", target)
    if switched.returncode != 0:
        raise ValueError(switched.stderr.strip() or "git switch failed")
    return {"status": "SWITCHED" if exists else "CREATED", "branch": target,
            "from": before or "detached HEAD"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "start"])
    parser.add_argument("scope", nargs="?")
    parser.add_argument("--type", choices=TYPES, default="feat")
    parser.add_argument("--project", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        if not args.project.is_dir():
            raise ValueError("project directory does not exist")
        if args.action == "start":
            if not args.scope:
                raise ValueError("start needs a scope")
            print(json.dumps(start(args.project, args.scope, args.type)))
            return 0
        branch = current_branch(args.project)
        status = "NO_GIT" if branch is None else "OK" if fits(branch) else "NOT_ON_TASK_BRANCH"
        print(json.dumps({"status": status, "branch": branch}))
        return 3 if status == "NOT_ON_TASK_BRANCH" else 0
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(json.dumps({"status": "ERROR", "message": str(error)}), file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
