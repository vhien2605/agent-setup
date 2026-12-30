"""Installation must isolate framework resources from the working project."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tarfile
import unittest


ROOT = Path(__file__).parents[1]
NPM = shutil.which("npm") or "npm"  # npm.cmd on Windows


class InstallationTests(unittest.TestCase):
    def test_cli_without_init_sets_up_current_project(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                ["node", str(ROOT / ".sdlc-kit/bin/sdlc-kit.mjs")],
                cwd=directory, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((Path(directory) / ".sdlc-kit/installation.json").is_file())

    def test_npm_install_automatically_sets_up_project(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            packed = subprocess.run(
                [NPM, "pack", "--json", "--pack-destination", str(root)],
                cwd=ROOT, capture_output=True, text=True, check=True,
            )
            tarball = root / json.loads(packed.stdout)[0]["filename"]
            project = root / "project"
            project.mkdir()
            (project / "package.json").write_text('{"name":"fixture","version":"1.0.0"}\n')
            result = subprocess.run([
                NPM, "install", "--save-dev", "--foreground-scripts",
                "--no-audit", "--no-fund", str(tarball),
            ], cwd=project, capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((project / ".sdlc-kit/installation.json").is_file())
            self.assertEqual(len(list((project / ".opencode/commands").glob("*.md"))), 37)
            self.assertFalse((project / "sdlc").exists())

    def test_postinstall_does_not_configure_global_or_npx_cache(self):
        for command, global_flag in (("install", "true"), ("exec", "false")):
            with self.subTest(command=command), tempfile.TemporaryDirectory() as directory:
                result = subprocess.run([
                    "node", str(ROOT / ".sdlc-kit/bin/postinstall.mjs"),
                ], env={**os.environ, "INIT_CWD": directory,
                        "npm_config_local_prefix": directory, "npm_command": command,
                        "npm_config_global": global_flag},
                    capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(list(Path(directory).iterdir()), [])

    def test_postinstall_leaves_existing_settings_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            kit = Path(directory) / ".sdlc-kit"
            kit.mkdir()
            marker = kit / "user.txt"
            marker.write_text("custom settings\n")
            result = subprocess.run([
                "node", str(ROOT / ".sdlc-kit/bin/postinstall.mjs"),
            ], env={**os.environ, "INIT_CWD": directory,
                    "npm_config_local_prefix": directory, "npm_command": "install",
                    "npm_config_global": "false"},
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(marker.read_text(), "custom settings\n")
            self.assertEqual({p.name for p in Path(directory).iterdir()}, {".sdlc-kit"})

    def test_npm_exec_from_tarball_sets_up_without_init(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            packed = subprocess.run(
                [NPM, "pack", "--json", "--pack-destination", str(root)],
                cwd=ROOT, capture_output=True, text=True, check=True,
            )
            tarball = root / json.loads(packed.stdout)[0]["filename"]
            project = root / "project"
            project.mkdir()
            result = subprocess.run([
                NPM, "exec", "--yes", "--cache", str(root / "cache"),
                "--package", str(tarball), "--", "sdlc-kit",
            ], cwd=project, capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual({p.name for p in project.iterdir()}, {
                ".sdlc-kit", ".claude", ".opencode",
            })
            self.assertFalse((root / "cache/.sdlc-kit").exists())

    def test_source_runtime_and_cli_live_only_in_hidden_directories(self):
        self.assertFalse((ROOT / "sdlc").exists())
        self.assertFalse((ROOT / "bin").exists())
        package = json.loads((ROOT / "package.json").read_text())
        self.assertEqual(package["bin"]["sdlc-kit"], ".sdlc-kit/bin/sdlc-kit.mjs")

    def install(self, project):
        return subprocess.run(
            ["node", str(ROOT / ".sdlc-kit/bin/sdlc-kit.mjs"), "init", "--project", str(project)],
            capture_output=True, text=True,
        )

    def test_install_preserves_project_and_installed_gate_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            for name in ("AGENTS.md", "CLAUDE.md", "app.py"):
                (project / name).write_text("existing project content\n")
            result = self.install(project)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual({p.name for p in project.iterdir()}, {
                "AGENTS.md", "CLAUDE.md", "app.py", ".sdlc-kit", ".claude", ".opencode",
            })
            self.assertEqual((project / "AGENTS.md").read_text(), "existing project content\n")
            self.assertEqual((project / "CLAUDE.md").read_text(), "existing project content\n")
            skills = list((project / ".claude/skills").glob("*/SKILL.md"))
            self.assertEqual(len(skills), 59)
            self.assertTrue(all(len(p.read_text().splitlines()) < 20 for p in skills))
            self.assertIn("$ARGUMENTS", (project / ".claude/skills/sdlc-setup/SKILL.md").read_text())
            self.assertEqual(len(list((project / ".opencode/commands").glob("*.md"))), 37)
            protocol = (project / ".sdlc-kit/workflows/README.md").read_text()
            self.assertIn(".sdlc/state/<scope>.json", protocol)
            self.assertIn(".sdlc-kit/scripts/validate.py", protocol)
            for path in (project / ".sdlc-kit").rglob("*.md"):
                self.assertNotIn("..sdlc-kit/", path.read_text(), str(path))
            gate = subprocess.run([
                sys.executable, str(project / ".sdlc-kit/scripts/validate.py"),
                "--project", str(project), "--framework",
            ], capture_output=True, text=True)
            self.assertEqual(gate.returncode, 0, gate.stdout + gate.stderr)
            self.assertEqual(json.loads(gate.stdout)["outcome"], "PASS")
            # Project artifacts remain outside the kit; missing human approval
            # must block, rather than fail due to an installed contract path.
            contract = json.loads((project / ".sdlc-kit/contracts/artifacts.json").read_text())[
                "contracts"]["context"]
            artifact = project / "overview.md"
            artifact.write_text(
                "---\nid: CONTEXT-001\nscope: installation-test\nstatus: IN_REVIEW\ndependencies: []\n"
                "traceability: []\n---\n" +
                "\n".join(f"## {section}\nVerified fixture facts.\n"
                          for section in contract["required_sections"])
            )
            state = project / "state.json"
            state.write_text(json.dumps({
                "schema_version": 1, "scope": "installation-test", "workflow": "setup",
                "phase": "onboarding", "profile": "standard",
                "artifacts": [{"id": "CONTEXT-001", "path": "overview.md",
                               "contract": "context", "status": "IN_REVIEW",
                               "dependencies": [], "traceability": []}],
            }))
            checked = subprocess.run([
                sys.executable, str(project / ".sdlc-kit/scripts/validate.py"),
                "--project", str(project), "--state", "state.json",
            ], capture_output=True, text=True)
            self.assertEqual(checked.returncode, 1)
            result = json.loads(checked.stdout)
            self.assertEqual(result["outcome"], "BLOCKED", result)
            self.assertTrue(any(c["code"] == "missing-approval" for c in result["checks"]))

    def test_existing_command_conflict_leaves_project_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            command = project / ".opencode/commands/sdlc-setup.md"
            command.parent.mkdir(parents=True)
            command.write_text("user command\n")
            result = self.install(project)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((project / ".sdlc-kit").exists())
            self.assertEqual(command.read_text(), "user command\n")

    def test_symlinked_native_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            project = Path(directory)
            (project / ".claude").symlink_to(outside, target_is_directory=True)
            result = self.install(project)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((project / ".sdlc-kit").exists())
            self.assertEqual(list(Path(outside).iterdir()), [])

    def test_help_lists_context_command(self):
        result = subprocess.run(["node", str(ROOT / ".sdlc-kit/bin/sdlc-kit.mjs"), "--help"],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("context save|read", result.stdout)

    def test_installed_project_runs_context_command(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            self.assertEqual(self.install(project).returncode, 0)
            result = subprocess.run(
                [sys.executable, str(project / ".sdlc-kit/scripts/context.py"), "read", "demo",
                 "--project", str(project)], text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stderr)["code"], "MISSING")

    def test_installed_project_gets_hook_script_but_no_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            self.assertEqual(self.install(project).returncode, 0)
            self.assertTrue((project / ".sdlc-kit/scripts/context_hook.py").is_file())
            self.assertFalse((project / ".claude/settings.json").exists())

    def test_installed_version_is_recorded_and_can_be_shown(self):
        version = json.loads((ROOT / "package.json").read_text())["version"]
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            result = self.install(project)
            self.assertIn(f"sdlc-kit {version}", result.stdout)
            record = project / ".sdlc-kit/installation.json"
            self.assertEqual(json.loads(record.read_text())["version"], version)
            command = [sys.executable, str(project / ".sdlc-kit/scripts/validate.py"), "--version"]
            shown = subprocess.run(command, text=True, capture_output=True)
            self.assertEqual((shown.returncode, shown.stdout.strip()), (0, f"sdlc-kit {version}"))
            old = json.loads(record.read_text())
            del old["version"]
            record.write_text(json.dumps(old))
            shown = subprocess.run(command, text=True, capture_output=True)
            self.assertEqual((shown.returncode, shown.stdout.strip()),
                             (0, "sdlc-kit unknown (installed before 0.7.0)"))
        for flag in ("--version", "-v"):
            shown = subprocess.run(["node", str(ROOT / ".sdlc-kit/bin/sdlc-kit.mjs"), flag],
                                   text=True, capture_output=True)
            self.assertEqual((shown.returncode, shown.stdout.strip()), (0, f"sdlc-kit {version}"))

    def test_install_without_a_terminal_leaves_gitnexus_off(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            result = self.install(project)
            self.assertIn("code-graph choose", result.stdout)
            self.assertFalse((project / ".sdlc").exists())

    def test_repeat_install_is_refused_without_overwriting(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            self.assertEqual(self.install(project).returncode, 0)
            marker = project / ".sdlc-kit/installation.json"
            original = marker.read_bytes()
            self.assertNotEqual(self.install(project).returncode, 0)
            self.assertEqual(marker.read_bytes(), original)

    def test_npm_tarball_excludes_development_artifacts_and_installs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            packed = subprocess.run(
                [NPM, "pack", "--json", "--pack-destination", str(root)],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(packed.returncode, 0, packed.stderr)
            metadata = json.loads(packed.stdout)[0]
            paths = [file["path"] for file in metadata["files"]]
            allowed = {".claude", ".opencode", ".sdlc-kit"}
            allowed_files = {"package.json", "README.md", "LICENSE", "THIRD_PARTY_NOTICES.md"}
            for path in paths:
                self.assertTrue(path in allowed_files or path.split("/")[0] in allowed, path)
                self.assertNotIn("__pycache__", path)
                self.assertNotIn("framework-design", path)
                self.assertNotIn(".sdlc/", path)
            with tarfile.open(root / metadata["filename"]) as archive:
                # Python before 3.10.12 has no filter; the archive was packed just above.
                archive.extractall(root / "unpacked",
                                   **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
            project = root / "project"
            project.mkdir()
            result = subprocess.run([
                "node", str(root / "unpacked/package/.sdlc-kit/bin/sdlc-kit.mjs"),
                "init", "--project", str(project),
            ], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            gate = subprocess.run([
                sys.executable, str(project / ".sdlc-kit/scripts/validate.py"),
                "--project", str(project), "--framework",
            ], capture_output=True, text=True)
            self.assertEqual(gate.returncode, 0, gate.stdout + gate.stderr)


if __name__ == "__main__":
    unittest.main()
