"""Close accepted scopes and record shared-document changes, each with one user decision.

`close` freezes a scope at its accepted snapshot, so code and rules changed by later scopes
no longer turn it red; `reopen` undoes that. `amend` records that a new accepted version of a
shared document (overview, constraints, glossary) leaves the unnamed scopes valid, instead of
re-approving every phase. Without `--response-ref` nothing is written: the command only shows
what it would do, for the question to the user. Git is not required.
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

Json = dict[str, Any]
HERE = Path(__file__).resolve().parent
CLOSABLE = ("verification", "code-review", "security", "performance", "completion", "release",
            "retrospective")
# Later code moves files and a newer kit changes its criteria; neither is this scope's defect.
LATER_WORK = {"broken-source-mapping", "missing-test-file", "stale-semantic-contract",
              "unaccepted-dependency"}
CRITERIA = {"missing-semantic-criterion", "invalid-semantic-criterion"}
# The recorded snapshots disagree. A user may accept that; failed or missing work never.
GAPS = {"stale-approval", "stale-dependency", "stale-evidence", "stale-source-evidence",
        "missing-evidence-output", "document-changed", "never-reviewed"}


def _load(name: str) -> Any:
    spec = importlib.util.spec_from_file_location(f"sdlc_{name}", HERE / f"{name}.py")
    if spec is None or spec.loader is None:
        raise ValueError(f"{name}.py is missing from the kit")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


V = _load("validate")


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def moment(value: Any) -> datetime.datetime:
    parsed = datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=datetime.timezone.utc)


def folder(root: Path, name: str) -> Path:
    """A real directory below `.sdlc`, created on demand and never reached through a link."""
    path = root / ".sdlc"
    for part in Path(name).parts:
        path = path / part
        if path.is_symlink() or (root / ".sdlc").is_symlink():
            raise ValueError(f"{path.relative_to(root)} must not be a symlink")
        path.mkdir(parents=True, exist_ok=True)
    return path


def write_new(path: Path, value: Json) -> None:
    if path.exists() or path.is_symlink():
        raise ValueError(f"{path.name} already exists")
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def load_state(root: Path, scope: str) -> Json:
    if not V.SCOPE_NAME.fullmatch(scope):
        raise ValueError(f"Invalid scope name: {scope!r}")
    path = V.contained(root, f".sdlc/state/{scope}.json")
    if not path.is_file():
        raise ValueError(f"No state for scope {scope}")
    state = json.loads(path.read_text(encoding="utf-8"))
    V.state_shape(state)
    if state["scope"] != scope:
        raise ValueError(f"State file {scope}.json names scope {state['scope']}")
    return dict(state)


def scope_names(root: Path) -> list[str]:
    states = V.contained(root, ".sdlc/state")
    return sorted(p.stem for p in states.glob("*.json") if V.SCOPE_NAME.fullmatch(p.stem))


def kit_root(root: Path) -> Path:
    return root if (root / ".sdlc-kit/contracts/artifacts.json").is_file() else HERE.parents[1]


def git_head(root: Path) -> str | None:
    try:
        result = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
                                capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    except OSError:
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def assess(root: Path, state: Json) -> Json:
    """Check the recorded snapshot against itself: what was accepted, reviewed and tested."""
    accepted = state.get("semantic_review", {}).get("artifact_hashes")
    accepted = accepted if isinstance(accepted, dict) else {}
    paths = {a["path"]: accepted.get(a["id"]) for a in state["artifacts"]}
    contracts = V.load_contracts(kit_root(root))
    checks: list[Json] = []
    versions = V.valid_versions(root, state, accepted)
    V.validate_acceptance(state, accepted, checks, versions)
    V.validate_review_and_evidence(
        root, state, accepted, checks, contracts, versions,
        source_fresh=lambda path, recorded: bool(recorded) and recorded == (paths.get(path) or recorded))
    V.validate_traceability(root, state, checks)

    def problem(code: str, message: str) -> None:
        V.check(checks, "closure", code, message, "BLOCKED")

    if state["phase"] not in CLOSABLE:
        problem("open-phase", f"phase {state['phase']} is still open; finish verification first")
    unseen = [a["path"] for a in state["artifacts"] if a["id"] not in accepted]
    if unseen:
        problem("never-reviewed", f"{len(unseen)} not in the last review, first {unseen[0]}")
    own = {a["path"]: a["id"] for a in state["artifacts"]
           if a["contract"] != "file" and state["scope"] in Path(a["path"]).parts}
    if not own:
        problem("no-own-document", "only shared project documents; a project-level scope stays open")
    documents, changed = {}, 0
    for artifact in state["artifacts"]:
        path = V.contained(root, artifact["path"])
        current = V.digest(path) if path.is_file() else None
        if artifact["path"] in own:
            documents[artifact["path"]] = current
            if current is None:
                problem("missing-document", artifact["path"])
            elif current != accepted.get(artifact["id"]):
                problem("document-changed", f"{artifact['path']} differs from its last review")
        elif current != accepted.get(artifact["id"]):
            changed += 1
    older_rules = {c["message"].split(": ")[0] for c in checks if c["code"] == "stale-semantic-contract"}
    gaps: list[str] = []
    blocking: list[str] = []
    not_run = [f"{c['code']}: {c['message']}" for c in checks if c["outcome"] == "NOT_RUN"]
    for item in checks:
        if item["outcome"] in {"PASS", "NOT_RUN"} or item["code"] in LATER_WORK or (
                item["code"] in CRITERIA and item["message"].split(": ")[0] in older_rules):
            continue
        (gaps if item["code"] in GAPS else blocking).append(f"{item['code']}: {item['message']}")
    status = "REFUSED" if blocking else "GAPS" if gaps else "READY"
    return {"status": status, "blocking": blocking, "gaps": gaps, "not_run": not_run,
            "documents": documents, "changed_since_acceptance": changed}


def close(root: Path, scope: str, answer: str | None, source: str, accept_gaps: bool) -> tuple[int, Json]:
    state = load_state(root, scope)
    if V.load_closure(root, scope) is not None:
        raise ValueError(f"{scope} is already closed")
    result = assess(root, state)
    documents = result.pop("documents")
    if result["status"] == "REFUSED" or (result["status"] == "GAPS" and not (answer and accept_gaps)):
        return 5, {"scope": scope, **result}
    if not answer:
        return 3, {"scope": scope, **result, "next": "ask the user, then repeat with --response-ref"}
    record = {"schema_version": 1, "scope": scope, "phase": state["phase"], "closed_at": now(),
              "source": source, "response_ref": answer, "state_sha256": V.state_fingerprint(state),
              "documents": documents, "gaps": result["gaps"], "not_run": result["not_run"],
              "git_head": git_head(root), "kit_version": V.kit_version()}
    write_new(folder(root, "closed") / f"{scope}.json", record)
    return 0, {"scope": scope, **result, "status": "CLOSED", "record": f".sdlc/closed/{scope}.json"}


def reopen(root: Path, scope: str, answer: str | None, source: str) -> tuple[int, Json]:
    load_state(root, scope)
    closure = V.load_closure(root, scope)
    if closure is None:
        raise ValueError(f"{scope} is not closed")
    if not answer:
        return 3, {"scope": scope, "status": "CLOSED", "next": "ask the user, then repeat with --response-ref"}
    stamp = now()
    history = folder(root, "closed/history") / f"{scope}-{stamp.replace(':', '')}.json"
    write_new(history, {**closure, "reopened_at": stamp, "reopened_source": source,
                        "reopened_response_ref": answer})
    (folder(root, "closed") / f"{scope}.json").unlink()
    return 0, {"scope": scope, "status": "OPEN", "history": history.relative_to(root).as_posix()}


def listing(root: Path) -> Json:
    rows = []
    for scope in scope_names(root):
        row: Json = {"scope": scope}
        try:
            state = load_state(root, scope)
            closed = V.load_closure(root, scope) is not None
            row.update(phase=state["phase"], status="CLOSED" if closed else "OPEN",
                       outcome=V.validate_project(root, state, kit_root(root))["outcome"])
            if not closed:
                row["closable"] = assess(root, state)["status"]
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            row.update(status="ERROR", message=str(error))
        rows.append(row)
    return {"scopes": rows}


def recorded_versions(state: Json, identity: str) -> set[Any]:
    """Versions of a document this scope's newest decisions, review and evidence refer to."""
    newest: dict[str, Json] = {}
    for approval in state.get("approvals", []):
        for name in approval.get("artifacts", {}):
            newest[name] = approval
    found = {a.get("artifacts", {}).get(identity) for a in newest.values()}
    found |= {a.get("dependencies", {}).get(identity) for a in newest.values()}
    found.add(state.get("semantic_review", {}).get("artifact_hashes", {}).get(identity))
    return found - {None}


def amend(root: Path, name: str, affects: str | None, since: str | None, summary: str | None,
          answer: str | None, source: str) -> tuple[int, Json]:
    path = V.contained(root, name)
    states = {scope: load_state(root, scope) for scope in scope_names(root)}
    holders = {scope: a["id"] for scope, state in states.items() for a in state["artifacts"]
               if a["path"] == name and a["contract"] in V.SHARED_CONTRACTS}
    if not holders or not path.is_file():
        return 5, {"status": "REFUSED", "message": f"{name} is not a shared overview, constraints "
                   "or glossary document of any scope; its own phase must be accepted again"}
    current = V.digest(path)
    decisions = sorted(((moment(a["timestamp"]), a["artifacts"][identity], a["decision"])
                        for scope, identity in holders.items() for a in states[scope]["approvals"]
                        if identity in a.get("artifacts", {})), key=lambda item: item[0])
    about_current = [decision for _, version, decision in decisions if version == current]
    if not about_current or about_current[-1] != "Accept":
        return 5, {"status": "REFUSED", "message": f"the current {name} is not accepted yet; "
                   "accept it in its own phase first"}
    accepted = [version for _, version, decision in decisions if decision == "Accept" and version != current]
    if since is not None and since not in accepted:
        raise ValueError("--from must be the full hash of an earlier accepted version")
    if not accepted:
        return 5, {"status": "REFUSED", "message": f"{name} has no earlier accepted version"}
    previous = since or accepted[-1]
    named = [] if affects in (None, "none") else [part.strip() for part in str(affects).split(",")]
    unknown = sorted(set(named) - set(states))
    if unknown:
        raise ValueError(f"Unknown scope in --affects: {', '.join(unknown)}")
    record = {"schema_version": 1, "path": name, "from": previous, "to": current, "decision": "Accept",
              "affects": named, "summary": summary or "", "timestamp": now(), "source": source,
              "response_ref": answer or ""}
    earlier = V.amendments(root)
    covers: list[str] = []
    still: list[str] = []
    for scope, identity in holders.items():
        if V.load_closure(root, scope) is not None:
            continue
        before = V.unaffected_versions(earlier, scope, name, current)
        after = V.unaffected_versions([*earlier, record], scope, name, current)
        used = recorded_versions(states[scope], identity)
        if used <= before:
            continue
        (covers if used <= after else still).append(scope)
    report = {"path": name, "from": previous, "to": current, "affects": named, "covers": covers,
              "still_stale": still}
    if not answer:
        return 3, {"status": "PREVIEW", **report,
                   "next": "ask the user which scopes the change affects, then repeat with "
                           "--affects none|<scope,...> --summary --response-ref"}
    if affects is None or not (summary or "").strip():
        raise ValueError("--affects none|<scope,...> and --summary are required with --response-ref")
    stamp = record["timestamp"].replace(":", "")
    target = folder(root, "amendments") / f"{stamp}-{path.stem.lower()}-{current[:8]}.json"
    write_new(target, record)
    return 0, {"status": "AMENDED", **report, "record": target.relative_to(root).as_posix()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list", "close", "reopen", "amend"])
    parser.add_argument("target", nargs="?", help="scope name, or the shared document for amend")
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--response-ref", help="reference to the user's actual answer")
    parser.add_argument("--source", default="question", help="runtime that asked the user")
    parser.add_argument("--accept-gaps", action="store_true",
                        help="the user saw the listed gaps and closes anyway")
    parser.add_argument("--affects", help="amend: none, or comma-separated scopes the change touches")
    parser.add_argument("--from", dest="since", help="amend: earlier accepted hash, default the previous one")
    parser.add_argument("--summary", help="amend: what changed, in one sentence")
    args = parser.parse_args(argv)
    try:
        if not args.project.is_dir():
            raise ValueError("project directory does not exist")
        root = args.project.resolve()
        answer = (args.response_ref or "").strip() or None
        if args.action != "list" and not args.target:
            raise ValueError(f"{args.action} needs a target")
        if args.action == "list":
            code, result = 0, listing(root)
        elif args.action == "close":
            code, result = close(root, args.target, answer, args.source, args.accept_gaps)
        elif args.action == "reopen":
            code, result = reopen(root, args.target, answer, args.source)
        else:
            code, result = amend(root, args.target, args.affects, args.since, args.summary,
                                 answer, args.source)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        code, result = 4, {"status": "ERROR", "message": str(error)}
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")  # a Windows pipe defaults to a legacy code page
    print(json.dumps(result, indent=1, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
