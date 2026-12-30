"""Install the kit through npm like a user does and run every command it brings.

    python tests/smoke_install.py <tarball or package spec>

Works on a packed tarball before a release and on `@hienvm6/sdlc-kit@latest` after it.
"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SUMMARY = {"phase": "design", "task": "Đánh giá địa điểm", "completed": [], "in_progress": [],
           "blockers": [], "decisions": [], "verification": [], "next_action": "Đọc lại thiết kế"}
STATE = {"schema_version": 1, "scope": "demo", "phase": "design", "artifacts": []}
ENV = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING", "CLAUDE_PROJECT_DIR")}


def run(command, folder, **extra):
    name = shutil.which(command[0]) or command[0]  # npm and npx are .cmd files on Windows
    result = subprocess.run([name, *command[1:]], cwd=folder, env=ENV, capture_output=True,
                            text=True, encoding="utf-8", errors="replace", timeout=240, **extra)
    print(f"$ {' '.join(command)[:150]} -> {result.returncode}", flush=True)
    if result.returncode != 0:
        raise SystemExit(f"FAILED in {folder}\n{(result.stdout + result.stderr)[-2500:]}")
    return result.stdout


def expect(condition, message):
    if not condition:
        raise SystemExit(f"FAILED: {message}")


def use(folder):
    """What an agent runs after the installation, with the machine's own default encoding."""
    kit = folder / ".sdlc-kit/scripts"
    (folder / "CONSTRAINTS.md").write_text("# Ràng buộc\n\n## Agent rules\n\n- Đặt tên rõ ràng.\n", encoding="utf-8")
    state = folder / ".sdlc/state/demo.json"
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps(STATE), encoding="utf-8")
    checked = json.loads(run([sys.executable, str(kit / "validate.py"), "--project", ".", "--framework"], folder))
    expect(checked["outcome"] == "PASS", "the installed kit is not intact")
    run([sys.executable, str(kit / "context.py"), "save", "demo"], folder, input=json.dumps(SUMMARY, ensure_ascii=False))
    read = json.loads(run([sys.executable, str(kit / "context.py"), "read", "demo"], folder))
    expect((read["status"], read["snapshot"]["summary"]) == ("CURRENT", SUMMARY), f"snapshot differs: {read}")
    event = json.dumps({"hook_event_name": "SessionStart", "cwd": str(folder)}, ensure_ascii=False)
    text = json.loads(run([sys.executable, str(kit / "context_hook.py")], folder, input=event))
    expect(SUMMARY["next_action"] in text["hookSpecificOutput"]["additionalContext"], "the hook lost the snapshot")
    run([sys.executable, str(kit / "agent_rules.py"), "sync"], folder)
    expect("Đặt tên rõ ràng" in (folder / "AGENTS.md").read_text(encoding="utf-8"), "AGENTS.md lost Vietnamese text")
    run([sys.executable, str(kit / "scope.py"), "list"], folder)
    run([sys.executable, str(kit / "code_graph.py"), "status"], folder)
    run([sys.executable, str(kit / "git_branch.py"), "check"], folder)


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # only this report; the kit's scripts keep the default
    sys.stderr.reconfigure(encoding="utf-8")
    spec = sys.argv[1]
    if Path(spec).is_file():
        spec = str(Path(spec).resolve())
    try:
        import yaml  # noqa: F401
        has_yaml = True
    except ImportError:
        has_yaml = False
    with tempfile.TemporaryDirectory() as directory:
        folders = {}
        for route in ("npm install", "npx"):
            folder = folders[route] = Path(directory) / f"Dự án {route}"
            folder.mkdir()
            (folder / "package.json").write_text('{"name": "demo", "version": "1.0.0"}\n', encoding="utf-8")
        said = run(["npm", "install", "--save-dev", "--foreground-scripts", "--no-audit", "--no-fund", spec],
                   folders["npm install"])
        said += run(["npx", "--yes", "--package", spec, "--", "sdlc-kit"], folders["npx"])
        print("\n".join(line for line in said.splitlines() if "sdlc-kit" in line or "PyYAML" in line or "`" in line))
        if not has_yaml:
            expect(said.count("-m pip install PyYAML") == 2, "a missing PyYAML was not announced")
            run([sys.executable, "-m", "pip", "install", "--quiet", "PyYAML"], directory)
        for folder in folders.values():
            use(folder)
        run(["npx", "sdlc-kit", "context", "read", "demo"], folders["npm install"])
    print("OK: npm install and npx both work")


if __name__ == "__main__":
    main()
