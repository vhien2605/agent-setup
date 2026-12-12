"""Install an isolated project-local SDLC kit; never overwrite existing files."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile


SOURCE = Path(__file__).resolve().parents[2]


def relocate(text: str) -> str:
    # Framework paths move; project state paths (.sdlc/) must never move.
    return re.sub(r"(?<![A-Za-z0-9_.-])sdlc/", ".sdlc-kit/", text)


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
        shutil.copytree(SOURCE / "sdlc", kit,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "install.py"))
        # Installation is a distribution transform, not an upstream source update.
        for path in kit.rglob("*"):
            if path.suffix in {".md", ".json", ".py"} and path.is_file():
                path.write_text(relocate(path.read_text()).replace(
                    "../../THIRD_PARTY_NOTICES.md", "../THIRD_PARTY_NOTICES.md"))
        shutil.copy2(SOURCE / "THIRD_PARTY_NOTICES.md", kit / "THIRD_PARTY_NOTICES.md")
        shutil.copy2(SOURCE / "LICENSE", kit / "LICENSE")
        for source in skills:
            name = source.parent.name
            text = relocate(source.read_text())
            procedure = kit / "skills" / name / "SKILL.md"
            procedure.parent.mkdir(parents=True)
            procedure.write_text(text)
            metadata = text.split("---", 2)[1]
            adapter = stage / ".claude/skills" / name / "SKILL.md"
            adapter.parent.mkdir(parents=True)
            adapter.write_text(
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
            adapter.write_text(relocate(source.read_text()))
        provenance_path = kit / "references/provenance.json"
        provenance = json.loads(provenance_path.read_text())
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
        provenance_path.write_text(json.dumps(provenance, indent=2) + "\n")
        (kit / "installation.json").write_text(json.dumps({
            "schema_version": 1, "layout": "project-local",
            "source": "agent-setup", "skills": 59, "commands": 37,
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
    try:
        install(args.project)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Install failed: {error}\n")
    print(f"Installed project-local SDLC kit in {args.project.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
