"""Install an isolated project-local SDLC kit; never overwrite existing files."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile

import code_graph

SOURCE = Path(__file__).resolve().parents[2]


def source_version() -> str:
    return str(json.loads((SOURCE / "package.json").read_text(encoding="utf-8"))["version"])


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, text: str) -> None:
    """The same bytes on every system; Windows would otherwise use its code page and CRLF."""
    path.write_text(text, encoding="utf-8", newline="\n")


def yaml_missing() -> bool:
    try:
        return importlib.util.find_spec("yaml") is None
    except ValueError:
        return True


def install(project: Path) -> None:
    project = project.resolve(strict=True)
    if not project.is_dir():
        raise ValueError("Target must be an existing project directory")
    skills = sorted((SOURCE / ".claude/skills").glob("sdlc-*/SKILL.md"))
    commands = sorted((SOURCE / ".opencode/commands").glob("sdlc-*.md"))
    if len(skills) != 59 or len(commands) != 37:
        raise ValueError("Source pack is incomplete")
    destinations = [project / ".sdlc-kit"]
    destinations.extend(project / ".claude/skills" / p.parent.name for p in skills)
    destinations.extend(project / ".opencode/commands" / p.name for p in commands)
    for destination in destinations:
        if destination.exists() or destination.is_symlink():
            raise ValueError(f"Refusing to overwrite: {destination}")
        for parent in destination.parents:
            if parent == project:
                break
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError(f"Unsafe target parent: {parent}")
    with tempfile.TemporaryDirectory(prefix=".sdlc-install-", dir=project) as directory:
        stage = Path(directory)
        kit = stage / ".sdlc-kit"
        shutil.copytree(SOURCE / ".sdlc-kit", kit,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "install.py", "bin"))
        # Only the notice link changes when installed alongside the copied notice.
        for path in kit.rglob("*"):
            if path.suffix in {".md", ".json", ".py"} and path.is_file():
                write(path, read(path).replace(
                    "../../THIRD_PARTY_NOTICES.md", "../THIRD_PARTY_NOTICES.md"))
        shutil.copy2(SOURCE / "THIRD_PARTY_NOTICES.md", kit / "THIRD_PARTY_NOTICES.md")
        shutil.copy2(SOURCE / "LICENSE", kit / "LICENSE")
        for source in skills:
            name = source.parent.name
            text = read(source)
            procedure = kit / "skills" / name / "SKILL.md"
            procedure.parent.mkdir(parents=True)
            write(procedure, text)
            metadata = text.split("---", 2)[1]
            adapter = stage / ".claude/skills" / name / "SKILL.md"
            adapter.parent.mkdir(parents=True)
            write(
                adapter,
                f"---{metadata}---\n"
                f"Read and follow [the project-local procedure]"
                f"(../../../.sdlc-kit/skills/{name}/SKILL.md).\n"
                "Invocation arguments: `$ARGUMENTS`.\n"
                "Resolve framework paths from the project root. Work only on the "
                "target project's code, artifacts and .sdlc state; never write "
                "project outputs into .sdlc-kit. Preserve existing project instructions.\n"
            )
        for source in commands:
            adapter = stage / ".opencode/commands" / source.name
            adapter.parent.mkdir(parents=True, exist_ok=True)
            write(adapter, read(source))
        provenance_path = kit / "references/provenance.json"
        provenance = json.loads(read(provenance_path))
        for asset in provenance["assets"]:
            path = stage / asset["local_path"]
            asset["local_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        for asset in provenance["wrapper_hashes"]:
            path = stage / asset["path"]
            asset["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        provenance["installation_note"] = (
            "Project-local paths and links transformed by installer; local hashes "
            "recomputed for installed bytes. Original upstream revisions/hashes retained."
        )
        write(provenance_path, json.dumps(provenance, indent=2) + "\n")
        write(kit / "installation.json", json.dumps({
            "schema_version": 1, "layout": "project-local",
            "source": "agent-setup", "version": source_version(), "skills": 59, "commands": 37,
            "note": "Existing installations are not overwritten. No global configuration changed.",
        }, indent=2) + "\n")
        # Preflight completed before publishing any kit or native adapter.
        (stage / ".sdlc-kit").rename(project / ".sdlc-kit")
        for source in skills:
            target = project / ".claude/skills" / source.parent.name
            target.parent.mkdir(parents=True, exist_ok=True)
            (stage / ".claude/skills" / source.parent.name).rename(target)
        for source in commands:
            target = project / ".opencode/commands" / source.name
            target.parent.mkdir(parents=True, exist_ok=True)
            (stage / ".opencode/commands" / source.name).rename(target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    args = parser.parse_args()
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")  # a Windows pipe defaults to a legacy code page
    try:
        install(args.project)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Install failed: {error}\n")
    print(f"Installed sdlc-kit {source_version()} in {args.project.resolve()}")
    if yaml_missing():
        print(f'The validator needs PyYAML. Install it with: "{sys.executable}" -m pip install PyYAML')
    # The kit is installed whatever happens here; GitNexus stays off without an answer.
    if code_graph.interactive():
        try:
            print(json.dumps(code_graph.choose(args.project.resolve())))
            return 0
        except (OSError, ValueError) as error:
            print(f"GitNexus is not enabled: {error}")
    print("Optional GitNexus code graph is off. To choose: "
          "python3 .sdlc-kit/scripts/code_graph.py choose (npx: sdlc-kit code-graph choose)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
