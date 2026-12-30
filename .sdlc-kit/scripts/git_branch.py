"""Task-branch flow for git projects; without git, work directly.

`start <scope>` creates or switches to `<type>/<scope>`, `push` publishes that branch and
`merge --user-approved` merges it into the default branch after the user said OK. It never
commits, force-pushes, stashes or deletes a branch.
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
    return subprocess.run(["git", "-C", str(project), *args], text=True, encoding="utf-8", errors="replace",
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


def remote(project: Path) -> str | None:
    names = _git(project, "remote").stdout.split()
    return "origin" if "origin" in names else names[0] if names else None


def default_branch(project: Path, name: str) -> str:
    head = _git(project, "symbolic-ref", "--short", "-q", f"refs/remotes/{name}/HEAD").stdout.strip()
    if head:
        return head.split("/", 1)[1]
    for candidate in ("main", "master"):
        if _git(project, "show-ref", "--verify", "--quiet",
                f"refs/remotes/{name}/{candidate}").returncode == 0:
            return candidate
    raise ValueError("cannot tell which branch is the default one")


def unpushed(project: Path, name: str, path: str, allowed: tuple[str, ...]) -> bool:
    """True unless the file's last change is committed and sits on a pushed task branch."""
    if _git(project, "status", "--porcelain", "--", path).stdout.strip():
        return True
    commit = _git(project, "log", "-1", "--format=%H", "--", path).stdout.strip()
    if not commit:
        return True
    refs = _git(project, "for-each-ref", "--contains", commit, "--format=%(refname)",
                f"refs/remotes/{name}").stdout.split()
    prefix = f"refs/remotes/{name}/"
    return not any(fits(ref.removeprefix(prefix), allowed) for ref in refs)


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
    wrong_branch = [("not-on-task-branch",
                     f"on {branch or 'a detached HEAD'}; expected "
                     f"{', '.join(a + '/' for a in allowed)}<scope>: "
                     "run git_branch.py start <scope> --type <type>")]
    name = remote(project)
    if name is None:
        return [] if fits(branch, allowed) else wrong_branch
    current = state.get("phase_artifacts") or [a["id"] for a in state["artifacts"]]
    code = [a["path"] for a in state.get("artifacts", [])
            if a.get("id") in current and a.get("contract") == "file"]
    failures = [("not-pushed", f"{path}: commit on the task branch, then git_branch.py push")
                for path in code if unpushed(project, name, path, allowed)]
    if fits(branch, allowed):
        return failures
    merged = bool(code) and branch == default_branch(project, name)
    return failures if merged else wrong_branch


def push(project: Path) -> dict[str, str]:
    branch, name = current_branch(project), remote(project)
    if branch is None:
        return {"status": "NO_GIT"}
    if name is None:
        return {"status": "NO_REMOTE", "branch": branch}
    if not fits(branch):
        raise ValueError(f"only a task branch is pushed here, not {branch or 'a detached HEAD'}")
    result = _git(project, "push", "-u", name, f"refs/heads/{branch}:refs/heads/{branch}")
    if result.returncode != 0:
        raise ValueError(result.stderr.strip() or "git push failed")
    return {"status": "PUSHED", "branch": branch, "remote": name}


def _checked(project: Path, *args: str) -> str:
    result = _git(project, *args)
    if result.returncode != 0:
        raise ValueError(f"git {args[0]} failed: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout.strip()


def merge(project: Path, approved: bool) -> dict[str, str]:
    branch, name = current_branch(project), None
    if branch is None:
        return {"status": "NO_GIT"}
    if not approved:
        raise ValueError("ask the user first; pass --user-approved only after they said to merge")
    name = remote(project)
    if name is None:
        raise ValueError("no remote: ask the user how to merge")
    if not fits(branch):
        raise ValueError(f"switch to the task branch to merge it, not {branch or 'a detached HEAD'}")
    if _checked(project, "status", "--porcelain", "--untracked-files=no"):
        raise ValueError("commit or discard the pending changes first")
    _checked(project, "fetch", name)
    head = _checked(project, "rev-parse", "HEAD")
    if _git(project, "rev-parse", f"refs/remotes/{name}/{branch}").stdout.strip() != head:
        raise ValueError("push the task branch first: git_branch.py push")
    target = default_branch(project, name)
    _checked(project, "switch", target)
    try:
        _checked(project, "merge", "--ff-only", f"{name}/{target}")
        before = _checked(project, "rev-parse", "HEAD")
        merged = _git(project, "merge", "--no-ff", "--no-edit", branch)
        if merged.returncode != 0:
            _git(project, "merge", "--abort")
            raise ValueError(f"merge conflict with {target}: update {branch} and test again")
        pushed = _git(project, "push", name, target)
        if pushed.returncode != 0:
            _checked(project, "reset", "--keep", before)
            raise ValueError(f"push of {target} was refused (protected branch? open a pull "
                             f"request instead): {pushed.stderr.strip()}")
    except ValueError:
        _git(project, "switch", branch)
        raise
    return {"status": "MERGED", "branch": branch, "into": target}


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
    parser.add_argument("action", choices=["check", "start", "push", "merge"])
    parser.add_argument("scope", nargs="?")
    parser.add_argument("--user-approved", action="store_true",
                        help="the user said to merge this branch")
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
        if args.action == "push":
            print(json.dumps(push(args.project)))
            return 0
        if args.action == "merge":
            print(json.dumps(merge(args.project, args.user_approved)))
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
