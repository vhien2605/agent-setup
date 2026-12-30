"""The kit must behave the same where Python has no directory descriptors and no UTF-8 default.

Windows is both. `C_LOCALE` gives a child process a non-UTF-8 default on POSIX; on Windows the
default already is a legacy code page, so the same tests cover it there unchanged.
"""

import ast
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scope_fixture import ScopeProject, document  # noqa: E402
import test_context as native  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".sdlc-kit/scripts"
CLI = ROOT / ".sdlc-kit/bin/sdlc-kit.mjs"
C_LOCALE = {**{k: v for k, v in os.environ.items() if k != "PYTHONIOENCODING"},
            "LC_ALL": "C", "PYTHONCOERCECLOCALE": "0", "PYTHONUTF8": "0"}
context = native.context


class WithoutDescriptors:
    """Run a native test class again with checked paths instead of directory descriptors."""

    def setUp(self):
        super().setUp()
        patch = mock.patch.object(context, "HAS_DIR_FD", False)
        patch.start()
        self.addCleanup(patch.stop)


class PathContextTests(WithoutDescriptors, native.ContextCliTests):
    pass


class PathPublicationTests(WithoutDescriptors, native.PublicationTests):
    pass


class PathNewestOnlyTests(WithoutDescriptors, native.NewestOnlyTests):
    pass


class PathSafetyTests(WithoutDescriptors, unittest.TestCase):
    def refused(self, project, path):
        state = project / ".sdlc/state/demo.json"
        state.write_text(json.dumps({"schema_version": 1, "scope": "demo", "phase": "design",
                                     "artifacts": [{"path": path}]}), encoding="utf-8")
        with self.subTest(path=path), self.assertRaises(context.ContextError) as caught:
            context.save_snapshot(project, "demo", native.SUMMARY)
        self.assertEqual(caught.exception.code, "UNSAFE_PATH")

    def test_windows_spellings_cannot_leave_the_project(self):
        with tempfile.TemporaryDirectory() as directory:
            project = native.make_project(Path(directory) / "app")
            (Path(directory) / "outside.md").write_text("secret", encoding="utf-8")
            for path in ("..\\outside.md", "docs\\..\\..\\outside.md", "C:outside.md", "C:/outside.md",
                         "notes.md:stream", "notes.md.", "notes.md "):
                self.refused(project, path)

    def test_a_linked_folder_inside_the_project_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            project = native.make_project(Path(directory) / "app")
            outside = Path(directory) / "outside"
            outside.mkdir()
            (outside / "a.md").write_text("secret", encoding="utf-8")
            (project / "docs").symlink_to(outside, target_is_directory=True)
            self.refused(project, "docs/a.md")

    @unittest.skipUnless(os.name == "nt", "junctions exist only on Windows")
    def test_a_junction_is_refused_like_a_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            project = native.make_project(Path(directory) / "app")
            outside = Path(directory) / "outside"
            outside.mkdir()
            (outside / "a.md").write_text("secret", encoding="utf-8")
            subprocess.run(["cmd", "/c", "mklink", "/J", str(project / "docs"), str(outside)],
                           check=True, capture_output=True)
            self.refused(project, "docs/a.md")


WITHOUT_UNIX = """
import os, runpy, sys
for name in ("O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK"):
    if hasattr(os, name):
        delattr(os, name)
os.supports_dir_fd = set()
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


class MissingUnixCallsTests(unittest.TestCase):
    def run_script(self, script, *args, **extra):
        return subprocess.run([sys.executable, "-c", WITHOUT_UNIX, str(SCRIPTS / script), *args],
                              capture_output=True, text=True, encoding="utf-8", **extra)

    def test_context_saves_and_reads(self):
        with tempfile.TemporaryDirectory() as directory:
            project = native.make_project(directory)
            saved = self.run_script("context.py", "save", "demo", "--project", str(project),
                                    input=json.dumps(native.SUMMARY))
            self.assertEqual(saved.returncode, 0, saved.stderr)
            read = self.run_script("context.py", "read", "demo", "--project", str(project))
            self.assertEqual(json.loads(read.stdout)["status"], "CURRENT", read.stderr)


class DefaultEncodingTests(unittest.TestCase):
    def run_script(self, script, *args, env=C_LOCALE, **extra):
        return subprocess.run([sys.executable, str(SCRIPTS / script), *args], env=env,
                              capture_output=True, text=True, encoding="utf-8", **extra)

    def test_an_installed_kit_is_intact_and_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            result = self.run_script("install.py", "--project", directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in ("workflows/README.md", "contracts/content-rules.json", "scripts/validate.py"):
                source = (ROOT / ".sdlc-kit" / name).read_bytes().replace(
                    b"../../THIRD_PARTY_NOTICES.md", b"../THIRD_PARTY_NOTICES.md")
                self.assertEqual((project / ".sdlc-kit" / name).read_bytes(), source, name)
            for path in [*project.glob(".sdlc-kit/**/*.md"), *project.glob(".claude/**/*.md")]:
                self.assertNotIn(b"\r\n", path.read_bytes(), path)
            checked = subprocess.run(
                [sys.executable, str(project / ".sdlc-kit/scripts/validate.py"), "--project",
                 directory, "--framework"], env=C_LOCALE, capture_output=True, text=True)
            self.assertEqual(json.loads(checked.stdout)["outcome"], "PASS", checked.stdout[-600:])

    def test_vietnamese_output_survives_a_legacy_code_page(self):
        env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
        with tempfile.TemporaryDirectory(suffix="-Đánh-giá") as directory:
            result = self.run_script("install.py", "--project", directory, env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Đánh-giá", result.stdout)

    def test_the_hook_reads_utf8_events(self):
        with tempfile.TemporaryDirectory(suffix="-Đánh-giá") as directory:
            native.make_project(directory)
            event = json.dumps({"hook_event_name": "SessionStart", "cwd": directory}, ensure_ascii=False)
            env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
            result = subprocess.run([sys.executable, str(SCRIPTS / "context_hook.py")],
                                    input=event.encode("utf-8"), capture_output=True,
                                    env={**env, "PYTHONIOENCODING": "cp1252"})
            self.assertIn(b"No snapshot exists", result.stdout)

    def test_every_text_read_and_write_names_its_encoding(self):
        missing = []
        for path in sorted(SCRIPTS.glob("*.py")):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if not isinstance(node, ast.Call):
                    continue
                function = node.func
                name = function.attr if isinstance(function, ast.Attribute) else getattr(function, "id", "")
                keywords = {item.arg for item in node.keywords}
                text = (name in ("read_text", "write_text")
                        or name in ("run", "Popen", "check_output") and "text" in keywords)
                if text and "encoding" not in keywords:
                    missing.append(f"{path.name}:{node.lineno}")
        self.assertEqual(missing, [])


class VietnameseScopeTests(ScopeProject):
    def setUp(self):
        super().setUp()
        self.write("docs/features/pay/plan.md",
                   document("pay:plan", ["base:constraints"], text="Đánh giá địa điểm."))
        self.state = self.accepted("pay")
        self.save()

    def run_script(self, script, *args, env):
        return subprocess.run([sys.executable, str(SCRIPTS / script), *args, "--project", str(self.root)],
                              env=env, capture_output=True, text=True, encoding="utf-8")

    def test_the_validator_reads_vietnamese_documents(self):
        result = self.run_script("validate.py", "--state", ".sdlc/state/pay.json", env=C_LOCALE)
        failed = [c for c in json.loads(result.stdout)["checks"] if c["outcome"] != "PASS"]
        self.assertEqual((result.returncode, failed), (0, []))

    def test_a_vietnamese_answer_is_recorded_and_printed(self):
        env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
        closed = self.run_script("scope.py", "close", "pay", "--response-ref", "Đồng ý đóng", env=env)
        self.assertEqual(closed.returncode, 0, closed.stdout + closed.stderr)
        record = json.loads((self.root / ".sdlc/closed/pay.json").read_text(encoding="utf-8"))
        self.assertIn("Đồng ý đóng", json.dumps(record, ensure_ascii=False))
        refused = self.run_script("scope.py", "close", "Đánh-giá", env=env)
        self.assertIn("Đánh-giá", json.loads(refused.stdout)["message"])


class SilentFailureTests(unittest.TestCase):
    def test_the_hook_says_when_snapshots_cannot_be_read(self):
        with tempfile.TemporaryDirectory() as directory:
            native.make_project(Path(directory) / "app")
            kit = Path(directory) / "scripts"
            kit.mkdir()
            hook = kit / "context_hook.py"
            hook.write_bytes((SCRIPTS / "context_hook.py").read_bytes())
            (kit / "context.py").write_text(
                "class ContextError(Exception): pass\n"
                "def read_snapshot(project, scope): raise AttributeError('no such call')\n",
                encoding="utf-8")
            event = {"hook_event_name": "SessionStart", "cwd": str(Path(directory) / "app")}
            env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
            result = subprocess.run([sys.executable, str(hook)], input=json.dumps(event), text=True,
                                    capture_output=True, env=env)
            self.assertEqual(result.returncode, 0)
            self.assertIn("unusable (AttributeError)", result.stdout)


class BatchLauncherTests(unittest.TestCase):
    def test_text_that_cmd_would_interpret_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            settings = Path(directory) / ".sdlc/settings.json"
            settings.parent.mkdir()
            settings.write_text('{"schema_version": 1, "code_graph": "enabled"}', encoding="utf-8")
            launcher = Path(directory) / "gitnexus.cmd"
            launcher.write_text("exit 0\n", encoding="utf-8")
            launcher.chmod(0o755)
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "code_graph.py"), "query", "a&calc", "--project", directory],
                env={**os.environ, "SDLC_GITNEXUS": str(launcher)}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 4)
            self.assertIn("cannot contain", result.stderr)


class PythonLookupTests(unittest.TestCase):
    """`python3` is often missing on Windows, or only a stub that opens the Store."""

    def launch(self, folder, *args):
        node = subprocess.run(["node", "-p", "process.execPath"], capture_output=True, text=True,
                              check=True).stdout.strip()
        return subprocess.run([node, str(CLI), *args], capture_output=True, text=True,
                              encoding="utf-8", env={**os.environ, "PATH": str(folder)})

    @unittest.skipIf(os.name == "nt", "fake commands are shell scripts")
    def test_a_stub_is_skipped_and_the_working_name_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            folder, project = Path(directory) / "bin", Path(directory) / "app"
            folder.mkdir()
            project.mkdir()
            for name, body in (("python3", "exit 49"), ("python", f'exec "{sys.executable}" "$@"')):
                (folder / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
                (folder / name).chmod(0o755)
            result = self.launch(folder, "--project", str(project))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((project / ".sdlc-kit/installation.json").is_file())
            self.assertIn("use `python` where the instructions say `python3`", result.stdout)

    def test_no_python_is_said_plainly(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.launch(directory, "--project", directory)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Python 3.10 or newer", result.stderr)

    def test_a_missing_yaml_library_is_named_with_its_command(self):
        code = ("import sys, runpy; sys.modules['yaml'] = None; sys.argv = sys.argv[1:]; "
                "sys.path.insert(0, str(__import__('pathlib').Path(sys.argv[0]).parent)); "
                "runpy.run_path(sys.argv[0], run_name='__main__')")
        with tempfile.TemporaryDirectory() as directory:
            installed = subprocess.run([sys.executable, "-c", code, str(SCRIPTS / "install.py"),
                                        "--project", directory], capture_output=True, text=True)
            self.assertEqual(installed.returncode, 0, installed.stderr)
            self.assertIn("-m pip install PyYAML", installed.stdout)
        checked = subprocess.run([sys.executable, "-c", code, str(SCRIPTS / "validate.py"), "--version"],
                                 capture_output=True, text=True)
        self.assertIn("-m pip install PyYAML", checked.stderr)


if __name__ == "__main__":
    unittest.main()
