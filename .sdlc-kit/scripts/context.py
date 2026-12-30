"""Project-local timestamped navigation snapshots."""
from __future__ import annotations

import datetime
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import subprocess
import sys
from typing import Any, Callable, Union

PHASES = {
    "onboarding", "constraints", "discovery", "business", "product", "requirements",
    "domain", "architecture", "design", "interfaces", "test-design", "planning",
    "implementation", "verification", "code-review", "security", "performance",
    "investigation", "refactoring", "completion", "release", "retrospective",
}
STATE_LIMIT = 8388608  # every evidence entry repeats all artifact hashes; snapshots stay small
SNAPSHOT_LIMIT = 131072
SUMMARY_LIMIT = 32768
TRACKED_LIMIT = 128  # paths fingerprinted one by one; beyond it code files share one record
DIGEST_CHARS = 16  # per code file in that record: enough to notice drift, never evidence
SHOWN_PATHS = 50
UNSUPPORTED = {errno.ENOSYS, errno.ENOTSUP, errno.EOPNOTSUPP, errno.EXDEV, errno.EINVAL}
# Windows has no directory descriptors. There a folder is held as its path, checked level by level;
# a folder swapped between the check and the use is not caught, which navigation notes can bear.
HAS_DIR_FD = os.open in os.supports_dir_fd and hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW")
JUNCTION = 0xA0000003  # stat.IO_REPARSE_TAG_MOUNT_POINT, a constant Python defines only on Windows
Folder = Union[int, Path]


class ContextError(Exception):
    def __init__(self, code: str, exit_code: int, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.exit_code = exit_code


def _error(code: str, exit_code: int = 2, detail: str = "") -> ContextError:
    text = code.replace("_", " ").lower()
    return ContextError(code, exit_code, f"{text}: {detail}" if detail else text)


def _invalid(detail: str) -> ContextError:
    return _error("INVALID_INPUT", detail=detail)


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise _invalid(f"duplicate JSON key {key[:80]!r}")
        result[key] = value
    return result


def _json(data: bytes, limit: int, what: str) -> Any:
    if len(data) > limit:
        raise _invalid(f"{what} is larger than {limit} bytes")
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_object,
                          parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
    except (UnicodeError, ValueError, RecursionError):
        raise _invalid(f"{what} is not valid JSON") from None


def _linked(info: os.stat_result) -> bool:
    """A symlink or a Windows junction; other reparse points, such as cloud files, are not links."""
    return stat.S_ISLNK(info.st_mode) or getattr(info, "st_reparse_tag", 0) == JUNCTION


def _lstat(folder: Folder, name: str) -> os.stat_result:
    if isinstance(folder, Path):
        return os.lstat(folder / name)
    return os.stat(name, dir_fd=folder, follow_symlinks=False)


def _close(folder: Folder) -> None:
    if isinstance(folder, int):
        os.close(folder)


def _directory(parent: Folder, name: str, create: bool = False) -> Folder:
    try:
        if isinstance(parent, Path):
            if create:
                try:
                    os.mkdir(parent / name, 0o700)
                except FileExistsError:
                    pass
            info = _lstat(parent, name)
            if _linked(info) or not stat.S_ISDIR(info.st_mode):
                raise _error("UNSAFE_PATH")
            return parent / name
        if create:
            try:
                os.mkdir(name, 0o700, dir_fd=parent)
            except FileExistsError:
                pass
        return os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    except FileNotFoundError:
        raise _error("MISSING") from None
    except OSError as exc:
        if exc.errno in (errno.ENOTDIR, errno.ELOOP):
            raise _error("UNSAFE_PATH") from None
        raise _error("IO_ERROR", 4) from None


def _root(project: Path) -> Folder:
    try:
        absolute = os.path.abspath(project)
        if not HAS_DIR_FD:
            folder: Folder = Path(Path(absolute).anchor)
            for part in Path(absolute).parts[1:]:
                folder = _directory(folder, part)
            return folder
        root: Folder = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            for part in absolute.split("/"):
                if part:
                    child = _directory(root, part)
                    _close(root)
                    root = child
            return root
        except BaseException:
            _close(root)
            raise
    except FileNotFoundError:
        raise _error("MISSING") from None
    except OSError as exc:
        if exc.errno in (errno.ENOTDIR, errno.ELOOP):
            raise _error("UNSAFE_PATH") from None
        raise _error("IO_ERROR", 4) from None


def _read_file(directory: Folder, name: str, limit: int | None = None) -> bytes:
    try:
        if isinstance(directory, Path):
            info = _lstat(directory, name)
            if _linked(info) or not stat.S_ISREG(info.st_mode):
                raise _error("UNSAFE_PATH")
            with open(directory / name, "rb") as source:
                return source.read() if limit is None else source.read(limit + 1)
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(fd, "rb") as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                raise _error("UNSAFE_PATH")
            return source.read() if limit is None else source.read(limit + 1)
    except FileNotFoundError:
        raise _error("MISSING") from None
    except OSError as exc:
        if exc.errno in (errno.ENOTDIR, errno.ELOOP):
            raise _error("UNSAFE_PATH") from None
        raise _error("IO_ERROR", 4) from None


def _path(value: Any) -> str:
    if not isinstance(value, str) or not value or len(value) > 2048:
        raise _invalid("a path must be text of 1 to 2048 characters")
    try:
        value.encode("utf-8")
    except UnicodeError:
        raise _invalid("a path is not valid UTF-8") from None
    parts = value.split("/")
    if value.startswith("/") or any(part in ("", ".", "..") for part in parts) or "\0" in value:
        raise _error("UNSAFE_PATH")
    # Windows also splits at a backslash, reads "C:" as a drive and drops a final dot or space.
    if not HAS_DIR_FD and any("\\" in part or ":" in part or part[-1] in ". " for part in parts):
        raise _error("UNSAFE_PATH")
    if parts[:2] == [".sdlc", "context"]:
        raise _error("UNSAFE_PATH")
    return value


def _with_parent(root: Folder, path: str) -> tuple[Folder, str]:
    parts = _path(path).split("/")
    parent = os.dup(root) if isinstance(root, int) else root
    try:
        for part in parts[:-1]:
            child = _directory(parent, part)
            _close(parent)
            parent = child
        return parent, parts[-1]
    except BaseException:
        _close(parent)
        raise


def _file(root: Folder, path: str, *, metadata: bool = False, limit: int | None = None,
          drift: bool = False) -> bytes | None:
    try:
        parent, name = _with_parent(root, path)
        try:
            if metadata or drift:
                info = _lstat(parent, name)
                if _linked(info):
                    raise _error("UNSAFE_PATH")
                if not stat.S_ISREG(info.st_mode):
                    if drift:
                        return None
                    raise _error("UNSAFE_PATH")
                if metadata:
                    return b""
            return _read_file(parent, name, limit)
        finally:
            _close(parent)
    except FileNotFoundError:
        if drift:
            return None
        raise _error("MISSING") from None
    except ContextError as exc:
        if drift and exc.code == "MISSING":
            return None
        raise
    except OSError as exc:
        if exc.errno in (errno.ELOOP, errno.ENOTDIR):
            raise _error("UNSAFE_PATH") from None
        raise _error("IO_ERROR", 4) from None


def _text(value: Any, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise _invalid(f"{field} is empty or not text")
    if len(value) > 2048:
        raise _invalid(f"{field} has {len(value)} characters, at most 2048")
    try:
        value.encode("utf-8")
    except UnicodeError:
        raise _invalid(f"{field} is not valid UTF-8") from None


def _phase(value: Any, field: str) -> str:
    if not isinstance(value, str) or value not in PHASES:
        raise _invalid(f"{field} is not a canonical phase")
    return value


def _summary(summary: Any, root: Folder, *, saving: bool) -> None:
    required = {"phase", "task", "completed", "in_progress", "blockers",
                "decisions", "verification", "next_action"}
    if not isinstance(summary, dict):
        raise _invalid("summary must be a JSON object")
    missing, unknown = required - set(summary), set(summary) - required - {"source_files"}
    if missing:
        raise _invalid(f"summary lacks {', '.join(sorted(missing))}")
    if unknown:
        raise _invalid(f"unknown summary field {sorted(unknown)[0][:80]!r}")
    _phase(summary["phase"], "summary phase")
    if summary["task"] is not None:
        _text(summary["task"], "task")
    _text(summary["next_action"], "next_action")
    for key in ("completed", "in_progress", "blockers", "decisions", "verification", "source_files"):
        values, allowed = summary.get(key, []), 64 if key == "source_files" else 32
        if not isinstance(values, list):
            raise _invalid(f"{key} must be a list")
        if len(values) > allowed:
            raise _invalid(f"{key} has {len(values)} entries, at most {allowed}")
        for value in values:
            if key in ("completed", "in_progress", "blockers"):
                _text(value, f"{key} entry")
            elif key == "source_files":
                _path(value)
            else:
                fields = {"decision", "rationale", "source"} if key == "decisions" else {"command", "status", "evidence"}
                if not isinstance(value, dict) or set(value) != fields:
                    raise _invalid(f"each {key} entry needs exactly {', '.join(sorted(fields))}")
                if key == "decisions":
                    _text(value["decision"], "decisions decision")
                    _text(value["rationale"], "decisions rationale")
                    pointer = value["source"]
                else:
                    _text(value["command"], "verification command")
                    if value["status"] not in ("PASS", "FAIL", "NOT_RUN"):
                        raise _invalid("verification status must be PASS, FAIL or NOT_RUN")
                    pointer = value["evidence"]
                    if pointer is None:
                        continue
                _text(pointer, f"{key} pointer")
                _path(pointer)
                if saving:
                    try:
                        _file(root, pointer, metadata=True)
                    except ContextError as exc:
                        raise _named(exc, pointer) from None


def _named(error: ContextError, path: str) -> ContextError:
    """Say which tracked path failed; the code and exit status stay the same."""
    return _error(error.code, error.exit_code, path[:200])


def _scope(scope: Any) -> None:
    if not isinstance(scope, str) or len(scope) > 64 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", scope):
        raise _invalid("scope must be a lowercase slug of at most 64 characters")


def _tracked(state: Any, scope: str, summary: dict[str, Any]) -> tuple[set[str], set[str]]:
    """Documents and code files a scope tracks, without the state file itself."""
    if not isinstance(state, dict) or type(state.get("schema_version")) is not int or state["schema_version"] != 1:
        raise _invalid("state must be an object with schema_version 1")
    if state.get("scope") != scope:
        raise _invalid(f"state names another scope than {scope}")
    artifacts, sources = state.get("artifacts"), state.get("source_files", [])
    if not isinstance(artifacts, list) or not isinstance(sources, list):
        raise _invalid("state artifacts and source_files must be lists")
    documents: set[str] = set()
    code = {_path(path) for path in sources + summary.get("source_files", [])}
    for artifact in artifacts:
        if not isinstance(artifact, dict) or "path" not in artifact:
            raise _invalid("every state artifact needs a path")
        (code if artifact.get("contract") == "file" else documents).add(_path(artifact["path"]))
    own = f".sdlc/state/{scope}.json"
    return documents - {own}, code - documents - {own}


def _digest(root: Folder, path: str) -> str:
    try:
        body = _file(root, path)
    except ContextError as exc:
        raise _named(exc, path) from None
    assert body is not None
    return hashlib.sha256(body).hexdigest()


def _head(project: Path) -> str | None:
    try:
        result = subprocess.run(["git", "-C", str(project), "rev-parse", "--verify", "HEAD"],
                                capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    except OSError:
        raise _error("IO_ERROR", 4) from None
    if result.returncode == 0 and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", result.stdout.strip()):
        return result.stdout.strip()
    if result.returncode == 128 and "not a git repository" in result.stderr:
        return None
    if result.returncode == 128 and "Needed a single revision" in result.stderr:
        try:
            ref = subprocess.run(["git", "-C", str(project), "symbolic-ref", "-q", "HEAD"],
                                 capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
            if ref.returncode == 0 and ref.stdout.strip().startswith("refs/heads/"):
                check = subprocess.run(["git", "-C", str(project), "show-ref", "--verify",
                                        "--quiet", ref.stdout.strip()],
                                       capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
                if check.returncode == 1 and not check.stderr:
                    return None
        except OSError:
            raise _error("IO_ERROR", 4) from None
    raise _error("IO_ERROR", 4)


def publish_snapshot(directory: Folder, temporary: str, final: str) -> None:
    """Atomically publish an already-fsynced sibling without overwriting."""
    try:
        if isinstance(directory, Path):
            os.link(directory / temporary, directory / final)
        else:
            os.link(temporary, final, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
    except FileExistsError:
        raise _error("COLLISION", 4) from None
    except (NotImplementedError, TypeError):
        raise _error("ATOMIC_UNSUPPORTED", 4) from None
    except OSError as exc:
        raise _error("ATOMIC_UNSUPPORTED" if exc.errno in UNSUPPORTED else "IO_ERROR", 4) from None


def save_snapshot(project: Path, scope: str, summary: Any, *,
                  clock: Callable[[], datetime.datetime] | None = None,
                  publish: Callable[[Folder, str, str], None] = publish_snapshot) -> dict[str, Any]:
    _scope(scope)
    project = Path(project)
    root = _root(project)
    descriptors = [root]
    try:
        _summary(summary, root, saving=True)
        own = f".sdlc/state/{scope}.json"
        state_bytes = _file(root, own, limit=STATE_LIMIT)
        assert state_bytes is not None
        state = _json(state_bytes, STATE_LIMIT, "state")
        documents, code = _tracked(state, scope, summary)
        if _phase(state.get("phase"), "state phase") != summary["phase"]:
            raise _invalid(f"summary phase is {summary['phase']}, state phase is {state['phase']}")
        grouped = 1 + len(documents) + len(code) > TRACKED_LIMIT
        single = documents if grouped else documents | code
        if 1 + len(single) > TRACKED_LIMIT:
            raise _invalid(f"scope tracks {1 + len(single)} documents including its state, "
                           f"at most {TRACKED_LIMIT}")
        hashes = {own: hashlib.sha256(state_bytes).hexdigest()}
        hashes.update((path, _digest(root, path)) for path in sorted(single))
        now = clock() if clock else datetime.datetime.now(datetime.timezone.utc)
        if not isinstance(now, datetime.datetime) or now.utcoffset() != datetime.timedelta(0):
            raise _invalid("clock must return UTC")
        stamp = now.strftime("%Y%m%dT%H%M%S%fZ")
        snapshot = {"schema_version": 1, "scope": scope, "saved_at": stamp,
                    "summary": summary, "repo": {"head": _head(project)}, "fingerprints": hashes}
        if grouped:
            snapshot["files"] = {"count": len(code), "digests": "".join(
                _digest(root, path)[:DIGEST_CHARS] for path in sorted(code))}
        body = json.dumps(snapshot, ensure_ascii=False).encode("utf-8")
        if len(body) > SNAPSHOT_LIMIT:
            raise _invalid(f"snapshot would be {len(body)} bytes, at most {SNAPSHOT_LIMIT} "
                           f"({len(hashes)} documents, {len(code)} code files); shorten the summary")
        sdlc = _directory(root, ".sdlc")
        descriptors.append(sdlc)
        context = _directory(sdlc, "context", create=True)
        descriptors.append(context)
        target = _directory(context, scope, create=True)
        descriptors.append(target)
        temporary = f".{secrets.token_hex(16)}.tmp"
        try:
            if isinstance(target, Path):
                fd = os.open(target / temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            else:
                fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600,
                             dir_fd=target)
            with os.fdopen(fd, "wb") as output:
                output.write(body)
                output.flush()
                try:
                    os.fsync(output.fileno())
                except OSError as exc:
                    raise _error("ATOMIC_UNSUPPORTED" if exc.errno in UNSUPPORTED else "IO_ERROR", 4) from None
            publish(target, temporary, f"{stamp}.json")
            if isinstance(target, Path):
                os.unlink(target / temporary)
            else:
                os.unlink(temporary, dir_fd=target)
        except ContextError:
            raise
        except OSError:
            raise _error("IO_ERROR", 4) from None
        return {"status": "SAVED", "snapshot_path": f".sdlc/context/{scope}/{stamp}.json"}
    finally:
        for folder in reversed(descriptors):
            _close(folder)


def _valid_files(files: Any) -> bool:
    return (isinstance(files, dict) and set(files) == {"count", "digests"} and
            type(files["count"]) is int and files["count"] > 0 and isinstance(files["digests"], str) and
            re.fullmatch(r"[0-9a-f]+", files["digests"]) is not None and
            len(files["digests"]) == files["count"] * DIGEST_CHARS)


def _changed_files(root: Folder, scope: str, snapshot: dict[str, Any]) -> list[str]:
    """Code files that drifted. The unchanged state supplies their order, so no path is stored twice."""
    data = _file(root, f".sdlc/state/{scope}.json", limit=STATE_LIMIT)
    assert data is not None
    paths = sorted(_tracked(_json(data, STATE_LIMIT, "state"), scope, snapshot["summary"])[1])
    files = snapshot["files"]
    if len(paths) != files["count"]:
        raise _invalid("snapshot does not match the files its state tracks")
    changed = []
    for index, path in enumerate(paths):
        body = _file(root, path, drift=True)
        recorded = files["digests"][index * DIGEST_CHARS:(index + 1) * DIGEST_CHARS]
        if body is None or hashlib.sha256(body).hexdigest()[:DIGEST_CHARS] != recorded:
            changed.append(path)
    return changed


def _printable(result: dict[str, Any]) -> dict[str, Any]:
    """What an agent needs to read; long digests and path lists only cost it context."""
    if "files" in result.get("snapshot", {}):
        snapshot = {**result["snapshot"], "files": {"count": result["snapshot"]["files"]["count"]}}
        return {**result, "snapshot": snapshot}
    changed = result.get("changed_paths", [])
    if len(changed) > SHOWN_PATHS:
        return {**result, "changed_paths": changed[:SHOWN_PATHS], "changed_count": len(changed)}
    return result


def read_snapshot(project: Path, scope: str) -> dict[str, Any]:
    _scope(scope)
    project = Path(project)
    root = _root(project)
    descriptors = [root]
    try:
        sdlc = _directory(root, ".sdlc")
        descriptors.append(sdlc)
        context = _directory(sdlc, "context")
        descriptors.append(context)
        target = _directory(context, scope)
        descriptors.append(target)
        candidates = []
        for name in os.listdir(target):
            if re.fullmatch(r"[0-9]{8}T[0-9]{12}Z\.json", name):
                try:
                    datetime.datetime.strptime(name[:-5], "%Y%m%dT%H%M%S%fZ")
                except ValueError:
                    continue
                candidates.append(name)
        if not candidates:
            raise _error("MISSING")
        name = max(candidates)
        snapshot = _json(_read_file(target, name, SNAPSHOT_LIMIT), SNAPSHOT_LIMIT, "snapshot")
        own = f".sdlc/state/{scope}.json"
        if (not isinstance(snapshot, dict) or
                set(snapshot) - {"files"} != {"schema_version", "scope", "saved_at", "summary", "repo",
                                              "fingerprints"} or
                type(snapshot["schema_version"]) is not int or snapshot["schema_version"] != 1 or
                snapshot["scope"] != scope or snapshot["saved_at"] != name[:-5] or
                not isinstance(snapshot["repo"], dict) or set(snapshot["repo"]) != {"head"} or
                not isinstance(snapshot["fingerprints"], dict) or
                not 1 <= len(snapshot["fingerprints"]) <= TRACKED_LIMIT or
                own not in snapshot["fingerprints"] or
                ("files" in snapshot and not _valid_files(snapshot["files"]))):
            raise _invalid("snapshot has an unexpected shape")
        head = snapshot["repo"]["head"]
        if head is not None and (not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", head)):
            raise _invalid("snapshot has an invalid git head")
        _summary(snapshot["summary"], root, saving=False)
        for path, digest in snapshot["fingerprints"].items():
            _path(path)
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise _invalid("snapshot has an invalid fingerprint")
        changed = []
        for path, digest in snapshot["fingerprints"].items():
            data = _file(root, path, drift=True)
            if data is None or hashlib.sha256(data).hexdigest() != digest:
                changed.append(path)
        if "files" in snapshot and own not in changed:
            changed += _changed_files(root, scope, snapshot)
        if _head(project) != head:
            changed.append("@git-head")
        snapshot_path = f".sdlc/context/{scope}/{name}"
        if changed:
            return {"status": "STALE", "snapshot_path": snapshot_path, "changed_paths": sorted(changed)}
        return {"status": "CURRENT", "snapshot_path": snapshot_path, "snapshot": snapshot}
    except OSError:
        raise _error("IO_ERROR", 4) from None
    finally:
        for folder in reversed(descriptors):
            _close(folder)


def main() -> int:
    args = sys.argv[1:]
    try:
        if len(args) not in (2, 4) or args[0] not in {"save", "read"} or (len(args) == 4 and args[2] != "--project"):
            raise _error("USAGE")
        project = Path(args[3]) if len(args) == 4 else Path.cwd()
        if args[0] == "save":
            data = _json(sys.stdin.buffer.read(SUMMARY_LIMIT + 1), SUMMARY_LIMIT, "summary")
            result = save_snapshot(project, args[1], data)
        else:
            result = read_snapshot(project, args[1])
        print(json.dumps(_printable(result)))
        return 3 if result["status"] == "STALE" else 0
    except ContextError as exc:
        print(json.dumps({"status": "ERROR", "code": exc.code, "message": str(exc)}), file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
