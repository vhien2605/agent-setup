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
from typing import Any, Callable

PHASES = {
    "onboarding", "constraints", "discovery", "business", "product", "requirements",
    "domain", "architecture", "design", "interfaces", "test-design", "planning",
    "implementation", "verification", "code-review", "security", "performance",
    "investigation", "refactoring", "completion", "release", "retrospective",
}
STATE_LIMIT = 1048576  # canonical state may grow with evidence; snapshots stay 131072
UNSUPPORTED = {errno.ENOSYS, errno.ENOTSUP, errno.EOPNOTSUPP, errno.EXDEV, errno.EINVAL}


class ContextError(Exception):
    def __init__(self, code: str, exit_code: int, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.exit_code = exit_code


def _error(code: str, exit_code: int = 2) -> ContextError:
    return ContextError(code, exit_code, code.replace("_", " ").lower())


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise _error("INVALID_INPUT")
        result[key] = value
    return result


def _json(data: bytes, limit: int) -> Any:
    if len(data) > limit:
        raise _error("INVALID_INPUT")
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_object,
                          parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
    except (UnicodeError, ValueError, RecursionError):
        raise _error("INVALID_INPUT") from None


def _directory(parent: int, name: str, create: bool = False) -> int:
    try:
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


def _root(project: Path) -> int:
    try:
        absolute = os.path.abspath(project)
        root = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            for part in absolute.split("/"):
                if part:
                    child = _directory(root, part)
                    os.close(root)
                    root = child
            return root
        except BaseException:
            os.close(root)
            raise
    except FileNotFoundError:
        raise _error("MISSING") from None
    except OSError as exc:
        if exc.errno in (errno.ENOTDIR, errno.ELOOP):
            raise _error("UNSAFE_PATH") from None
        raise _error("IO_ERROR", 4) from None


def _read_file(directory: int, name: str, limit: int | None = None) -> bytes:
    try:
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
        raise _error("INVALID_INPUT")
    try:
        value.encode("utf-8")
    except UnicodeError:
        raise _error("INVALID_INPUT") from None
    parts = value.split("/")
    if value.startswith("/") or any(part in ("", ".", "..") for part in parts) or "\0" in value:
        raise _error("UNSAFE_PATH")
    if parts[:2] == [".sdlc", "context"]:
        raise _error("UNSAFE_PATH")
    return value


def _with_parent(root: int, path: str) -> tuple[int, str]:
    parts = _path(path).split("/")
    parent = os.dup(root)
    try:
        for part in parts[:-1]:
            child = _directory(parent, part)
            os.close(parent)
            parent = child
        return parent, parts[-1]
    except BaseException:
        os.close(parent)
        raise


def _file(root: int, path: str, *, metadata: bool = False, limit: int | None = None,
          drift: bool = False) -> bytes | None:
    try:
        parent, name = _with_parent(root, path)
        try:
            if metadata or drift:
                info = os.stat(name, dir_fd=parent, follow_symlinks=False)
                if stat.S_ISLNK(info.st_mode):
                    raise _error("UNSAFE_PATH")
                if not stat.S_ISREG(info.st_mode):
                    if drift:
                        return None
                    raise _error("UNSAFE_PATH")
                if metadata:
                    return b""
            return _read_file(parent, name, limit)
        finally:
            os.close(parent)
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


def _text(value: Any) -> None:
    if not isinstance(value, str) or not value.strip() or len(value) > 2048:
        raise _error("INVALID_INPUT")
    try:
        value.encode("utf-8")
    except UnicodeError:
        raise _error("INVALID_INPUT") from None


def _summary(summary: Any, root: int, *, saving: bool) -> None:
    required = {"phase", "task", "completed", "in_progress", "blockers",
                "decisions", "verification", "next_action"}
    if not isinstance(summary, dict) or not required <= set(summary) or set(summary) - required - {"source_files"}:
        raise _error("INVALID_INPUT")
    if not isinstance(summary["phase"], str) or summary["phase"] not in PHASES:
        raise _error("INVALID_INPUT")
    if summary["task"] is not None:
        _text(summary["task"])
    _text(summary["next_action"])
    for key in ("completed", "in_progress", "blockers", "decisions", "verification", "source_files"):
        values = summary.get(key, [])
        if not isinstance(values, list) or len(values) > (64 if key == "source_files" else 32):
            raise _error("INVALID_INPUT")
        for value in values:
            if key in ("completed", "in_progress", "blockers"):
                _text(value)
            elif key == "source_files":
                _path(value)
            else:
                fields = {"decision", "rationale", "source"} if key == "decisions" else {"command", "status", "evidence"}
                if not isinstance(value, dict) or set(value) != fields:
                    raise _error("INVALID_INPUT")
                if key == "decisions":
                    _text(value["decision"])
                    _text(value["rationale"])
                    pointer = value["source"]
                else:
                    _text(value["command"])
                    if value["status"] not in ("PASS", "FAIL", "NOT_RUN"):
                        raise _error("INVALID_INPUT")
                    pointer = value["evidence"]
                    if pointer is None:
                        continue
                _text(pointer)
                _path(pointer)
                if saving:
                    _file(root, pointer, metadata=True)


def _scope(scope: Any) -> None:
    if not isinstance(scope, str) or len(scope) > 64 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", scope):
        raise _error("INVALID_INPUT")


def _head(project: Path) -> str | None:
    try:
        result = subprocess.run(["git", "-C", str(project), "rev-parse", "--verify", "HEAD"],
                                capture_output=True, text=True, check=False)
    except OSError:
        raise _error("IO_ERROR", 4) from None
    if result.returncode == 0 and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", result.stdout.strip()):
        return result.stdout.strip()
    if result.returncode == 128 and "not a git repository" in result.stderr:
        return None
    if result.returncode == 128 and "Needed a single revision" in result.stderr:
        try:
            ref = subprocess.run(["git", "-C", str(project), "symbolic-ref", "-q", "HEAD"],
                                 capture_output=True, text=True, check=False)
            if ref.returncode == 0 and ref.stdout.strip().startswith("refs/heads/"):
                check = subprocess.run(["git", "-C", str(project), "show-ref", "--verify",
                                        "--quiet", ref.stdout.strip()],
                                       capture_output=True, text=True, check=False)
                if check.returncode == 1 and not check.stderr:
                    return None
        except OSError:
            raise _error("IO_ERROR", 4) from None
    raise _error("IO_ERROR", 4)


def publish_snapshot(directory: int, temporary: str, final: str) -> None:
    """Atomically publish an already-fsynced sibling without overwriting."""
    try:
        os.link(temporary, final, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
    except FileExistsError:
        raise _error("COLLISION", 4) from None
    except (NotImplementedError, TypeError):
        raise _error("ATOMIC_UNSUPPORTED", 4) from None
    except OSError as exc:
        raise _error("ATOMIC_UNSUPPORTED" if exc.errno in UNSUPPORTED else "IO_ERROR", 4) from None


def save_snapshot(project: Path, scope: str, summary: Any, *,
                  clock: Callable[[], datetime.datetime] | None = None,
                  publish: Callable[[int, str, str], None] = publish_snapshot) -> dict[str, Any]:
    _scope(scope)
    project = Path(project)
    root = _root(project)
    descriptors = [root]
    try:
        _summary(summary, root, saving=True)
        own = f".sdlc/state/{scope}.json"
        state_bytes = _file(root, own, limit=STATE_LIMIT)
        assert state_bytes is not None
        state = _json(state_bytes, STATE_LIMIT)
        if (not isinstance(state, dict) or type(state.get("schema_version")) is not int or
                state["schema_version"] != 1 or state.get("scope") != scope or
                not isinstance(state.get("phase"), str) or state["phase"] not in PHASES or
                state["phase"] != summary["phase"]):
            raise _error("INVALID_INPUT")
        artifacts = state.get("artifacts")
        sources = state.get("source_files", [])
        if not isinstance(artifacts, list) or not isinstance(sources, list):
            raise _error("INVALID_INPUT")
        paths = {own}
        for artifact in artifacts:
            if not isinstance(artifact, dict) or "path" not in artifact:
                raise _error("INVALID_INPUT")
            paths.add(_path(artifact["path"]))
        for path in sources + summary.get("source_files", []):
            paths.add(_path(path))
        if len(paths) > 128:
            raise _error("INVALID_INPUT")
        hashes = {own: hashlib.sha256(state_bytes).hexdigest()}
        for path in sorted(paths - {own}):
            body = _file(root, path)
            assert body is not None
            hashes[path] = hashlib.sha256(body).hexdigest()
        now = clock() if clock else datetime.datetime.now(datetime.timezone.utc)
        if not isinstance(now, datetime.datetime) or now.utcoffset() != datetime.timedelta(0):
            raise _error("INVALID_INPUT")
        stamp = now.strftime("%Y%m%dT%H%M%S%fZ")
        snapshot = {"schema_version": 1, "scope": scope, "saved_at": stamp,
                    "summary": summary, "repo": {"head": _head(project)}, "fingerprints": hashes}
        body = json.dumps(snapshot, ensure_ascii=False).encode("utf-8")
        if len(body) > 131072:
            raise _error("INVALID_INPUT")
        sdlc = _directory(root, ".sdlc")
        descriptors.append(sdlc)
        context = _directory(sdlc, "context", create=True)
        descriptors.append(context)
        target = _directory(context, scope, create=True)
        descriptors.append(target)
        temporary = f".{secrets.token_hex(16)}.tmp"
        try:
            fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=target)
            with os.fdopen(fd, "wb") as output:
                output.write(body)
                output.flush()
                try:
                    os.fsync(output.fileno())
                except OSError as exc:
                    raise _error("ATOMIC_UNSUPPORTED" if exc.errno in UNSUPPORTED else "IO_ERROR", 4) from None
            publish(target, temporary, f"{stamp}.json")
            os.unlink(temporary, dir_fd=target)
        except ContextError:
            raise
        except OSError:
            raise _error("IO_ERROR", 4) from None
        return {"status": "SAVED", "snapshot_path": f".sdlc/context/{scope}/{stamp}.json"}
    finally:
        for fd in reversed(descriptors):
            os.close(fd)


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
        snapshot = _json(_read_file(target, name, 131072), 131072)
        own = f".sdlc/state/{scope}.json"
        if (not isinstance(snapshot, dict) or
                set(snapshot) != {"schema_version", "scope", "saved_at", "summary", "repo", "fingerprints"} or
                type(snapshot["schema_version"]) is not int or snapshot["schema_version"] != 1 or
                snapshot["scope"] != scope or snapshot["saved_at"] != name[:-5] or
                not isinstance(snapshot["repo"], dict) or set(snapshot["repo"]) != {"head"} or
                not isinstance(snapshot["fingerprints"], dict) or
                not 1 <= len(snapshot["fingerprints"]) <= 128 or own not in snapshot["fingerprints"]):
            raise _error("INVALID_INPUT")
        head = snapshot["repo"]["head"]
        if head is not None and (not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", head)):
            raise _error("INVALID_INPUT")
        _summary(snapshot["summary"], root, saving=False)
        for path, digest in snapshot["fingerprints"].items():
            _path(path)
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise _error("INVALID_INPUT")
        changed = []
        for path, digest in snapshot["fingerprints"].items():
            data = _file(root, path, drift=True)
            if data is None or hashlib.sha256(data).hexdigest() != digest:
                changed.append(path)
        if _head(project) != head:
            changed.append("@git-head")
        snapshot_path = f".sdlc/context/{scope}/{name}"
        if changed:
            return {"status": "STALE", "snapshot_path": snapshot_path, "changed_paths": sorted(changed)}
        return {"status": "CURRENT", "snapshot_path": snapshot_path, "snapshot": snapshot}
    except OSError:
        raise _error("IO_ERROR", 4) from None
    finally:
        for fd in reversed(descriptors):
            os.close(fd)


def main() -> int:
    args = sys.argv[1:]
    try:
        if len(args) not in (2, 4) or args[0] not in {"save", "read"} or (len(args) == 4 and args[2] != "--project"):
            raise _error("USAGE")
        project = Path(args[3]) if len(args) == 4 else Path.cwd()
        if args[0] == "save":
            data = _json(sys.stdin.buffer.read(32769), 32768)
            result = save_snapshot(project, args[1], data)
        else:
            result = read_snapshot(project, args[1])
        print(json.dumps(result))
        return 3 if result["status"] == "STALE" else 0
    except ContextError as exc:
        print(json.dumps({"status": "ERROR", "code": exc.code, "message": str(exc)}), file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
