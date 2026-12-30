"""Behavioral tests for the local context CLI and snapshot contract."""

import json
import importlib.util
import datetime
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / ".sdlc-kit/bin/sdlc-kit.mjs"
SPEC = importlib.util.spec_from_file_location("context_runtime", ROOT / ".sdlc-kit/scripts/context.py")
context = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(context)


class ContextCliTests(unittest.TestCase):
    def test_unborn_git_is_null_and_head_change_is_stale(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            subprocess.run(["git", "init", "-q", "-b", "main", directory], check=True)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text('{"schema_version":1,"scope":"demo","phase":"design","artifacts":[]}')
            summary = {"phase": "design", "task": None, "completed": [], "in_progress": [],
                       "blockers": [], "decisions": [], "verification": [], "next_action": "review"}
            saved = context.save_snapshot(project, "demo", summary)
            self.assertIsNone(context.read_snapshot(project, "demo")["snapshot"]["repo"]["head"])
            subprocess.run(["git", "-C", directory, "-c", "user.name=Test", "-c",
                            "user.email=test@example.invalid", "commit", "--allow-empty",
                            "-qm", "initial"], check=True)
            self.assertEqual(context.read_snapshot(project, "demo"),
                             {"status": "STALE", "snapshot_path": saved["snapshot_path"],
                              "changed_paths": ["@git-head"]})

    def test_broken_git_head_is_io_error_not_unborn(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            subprocess.run(["git", "init", "-q", "-b", "main", directory], check=True)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text('{"schema_version":1,"scope":"demo","phase":"design","artifacts":[]}')
            (project / ".git/refs/heads/main").write_text("broken\n")
            summary = {"phase": "design", "task": None, "completed": [], "in_progress": [],
                       "blockers": [], "decisions": [], "verification": [], "next_action": "review"}
            with self.assertRaises(context.ContextError) as caught:
                context.save_snapshot(project, "demo", summary)
            self.assertEqual((caught.exception.code, caught.exception.exit_code), ("IO_ERROR", 4))

    def test_project_parent_symlink_is_unsafe(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "real/project/.sdlc/state").mkdir(parents=True)
            (root / "link").symlink_to(root / "real", target_is_directory=True)
            state = root / "real/project/.sdlc/state/demo.json"
            state.write_text('{"schema_version":1,"scope":"demo","phase":"design","artifacts":[]}')
            summary = {"phase": "design", "task": None, "completed": [], "in_progress": [],
                       "blockers": [], "decisions": [], "verification": [], "next_action": "review"}
            with self.assertRaises(context.ContextError) as caught:
                context.save_snapshot(root / "link/project", "demo", summary)
            self.assertEqual(caught.exception.code, "UNSAFE_PATH")

    def test_newest_invalid_and_stale_missing_never_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text(json.dumps({"schema_version": 1, "scope": "demo",
                                         "phase": "design", "artifacts": []}))
            summary = {"phase": "design", "task": None, "completed": [], "in_progress": [],
                       "blockers": [], "decisions": [], "verification": [], "next_action": "review"}
            first = context.save_snapshot(project, "demo", summary, clock=lambda: datetime.datetime(
                2026, 12, 20, 12, 0, 0, tzinfo=datetime.timezone.utc))
            second = context.save_snapshot(project, "demo", summary, clock=lambda: datetime.datetime(
                2026, 12, 20, 12, 0, 1, tzinfo=datetime.timezone.utc))
            os.utime(project / first["snapshot_path"], (2000000000, 2000000000))
            self.assertEqual(context.read_snapshot(project, "demo")["snapshot_path"], second["snapshot_path"])
            state.unlink()
            self.assertEqual(context.read_snapshot(project, "demo")["changed_paths"], [".sdlc/state/demo.json"])
            (project / second["snapshot_path"]).write_text('{"broken":')
            with self.assertRaises(context.ContextError) as caught:
                context.read_snapshot(project, "demo")
            self.assertEqual(caught.exception.code, "INVALID_INPUT")

    def test_cli_rejects_non_json_constants_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text('{"schema_version":1,"scope":"demo","phase":"design","artifacts":[]}')
            valid = '{"phase":"design","task":null,"completed":[],"in_progress":[],"blockers":[],"decisions":[],"verification":[],"next_action":"review"}'
            for payload in (valid[:-1] + ',"extra":NaN}', valid[:-1] + ',"phase":"design"}'):
                with self.subTest(payload=payload):
                    result = subprocess.run(["node", str(CLI), "context", "save", "demo",
                                             "--project", directory], input=payload, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(json.loads(result.stderr)["code"], "INVALID_INPUT")
            state.write_text('{"schema_version":1,"scope":"demo","phase":"design","artifacts":[],"extra":Infinity}')
            result = subprocess.run(["node", str(CLI), "context", "save", "demo", "--project", directory],
                                    input=valid, text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stderr)["code"], "INVALID_INPUT")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs named pipes in the file system")
    def test_fifo_newest_is_rejected_without_blocking(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / ".sdlc/context/demo"
            folder.mkdir(parents=True)
            os.mkfifo(folder / "20261220T120000000000Z.json")
            result = subprocess.run(["node", str(CLI), "context", "read", "demo", "--project", directory],
                                    text=True, capture_output=True, timeout=5)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stderr)["code"], "UNSAFE_PATH")

    def test_capture_race_is_stale_and_collision_preserves_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text(json.dumps({"schema_version": 1, "scope": "demo", "phase": "design", "artifacts": []}))
            summary = {"phase": "design", "task": None, "completed": [], "in_progress": [],
                       "blockers": [], "decisions": [], "verification": [], "next_action": "review"}
            clock = lambda: datetime.datetime(2026, 12, 20, tzinfo=datetime.timezone.utc)
            def mutate_then_publish(fd, temporary, final):
                state.write_text(state.read_text() + " ")
                context.publish_snapshot(fd, temporary, final)
            saved = context.save_snapshot(project, "demo", summary, clock=clock, publish=mutate_then_publish)
            path = project / saved["snapshot_path"]
            original = path.read_bytes()
            self.assertEqual(context.read_snapshot(project, "demo")["changed_paths"], [".sdlc/state/demo.json"])
            with self.assertRaises(context.ContextError) as caught:
                context.save_snapshot(project, "demo", summary, clock=clock)
            self.assertEqual(caught.exception.code, "COLLISION")
            self.assertEqual(path.read_bytes(), original)

    def test_cli_input_and_state_byte_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state_json = b'{"schema_version":1,"scope":"demo","phase":"design","artifacts":[]}'
            summary = b'{"phase":"design","task":null,"completed":[],"in_progress":[],"blockers":[],"decisions":[],"verification":[],"next_action":"review"}'
            state.write_bytes(state_json + b" " * (context.STATE_LIMIT - len(state_json)))
            command = ["node", str(CLI), "context", "save", "demo", "--project", directory]
            payload = summary + b" " * (32768 - len(summary))
            result = subprocess.run(command, input=payload, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = subprocess.run(command, input=payload + b" ", capture_output=True)
            self.assertEqual((result.returncode, json.loads(result.stderr)["code"]), (2, "INVALID_INPUT"))
            state.write_bytes(state.read_bytes() + b" ")
            result = subprocess.run(command, input=summary, capture_output=True)
            self.assertEqual((result.returncode, json.loads(result.stderr)["code"]), (2, "INVALID_INPUT"))

    def test_context_fingerprint_path_and_symlink_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            summary = {"phase": "design", "task": None, "completed": [], "in_progress": [],
                       "blockers": [], "decisions": [], "verification": [], "next_action": "review"}
            for path in (".sdlc/context/other/history.json", "../outside"):
                state.write_text(json.dumps({"schema_version": 1, "scope": "demo", "phase": "design",
                                             "artifacts": [{"path": path}]}))
                with self.subTest(path=path), self.assertRaises(context.ContextError) as caught:
                    context.save_snapshot(project, "demo", summary)
                self.assertEqual(caught.exception.code, "UNSAFE_PATH")
            (project / "real").write_text("data")
            (project / "link").symlink_to("real")
            state.write_text(json.dumps({"schema_version": 1, "scope": "demo", "phase": "design",
                                         "artifacts": [{"path": "link"}]}))
            with self.assertRaises(context.ContextError) as caught:
                context.save_snapshot(project, "demo", summary)
            self.assertEqual(caught.exception.code, "UNSAFE_PATH")

    def test_summary_schema_boundaries(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text('{"schema_version":1,"scope":"demo","phase":"design","artifacts":[]}')
            summary = {"phase": "design", "task": "x" * 2048, "completed": ["x"] * 32,
                       "in_progress": [], "blockers": [], "decisions": [], "verification": [],
                       "next_action": "review"}
            context.save_snapshot(project, "demo", summary)
            for key, value in (("task", "x" * 2049), ("completed", ["x"] * 33),
                               ("next_action", " "), ("phase", True), ("extra", 1)):
                invalid = dict(summary)
                invalid[key] = value
                with self.subTest(key=key), self.assertRaises(context.ContextError) as caught:
                    context.save_snapshot(project, "demo", invalid)
                self.assertEqual(caught.exception.code, "INVALID_INPUT")

    def test_fingerprint_count_boundary_and_source_file_count(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            for number in range(128):
                (project / f"f{number}").write_text(str(number))
            summary = {"phase": "design", "task": None, "completed": [], "in_progress": [],
                       "blockers": [], "decisions": [], "verification": [], "next_action": "review",
                       "source_files": [f"f{n}" for n in range(64)]}
            data = {"schema_version": 1, "scope": "demo", "phase": "design",
                    "artifacts": [{"path": f"f{n}"} for n in range(64, 127)]}
            state.write_text(json.dumps(data))
            saved = context.save_snapshot(project, "demo", summary)
            body = json.loads((project / saved["snapshot_path"]).read_text())
            self.assertEqual(len(body["fingerprints"]), 128)
            data["artifacts"].append({"path": "f127"})
            state.write_text(json.dumps(data))
            saved = context.save_snapshot(project, "demo", summary)
            body = json.loads((project / saved["snapshot_path"]).read_text())
            self.assertEqual((len(body["fingerprints"]), body["files"]["count"]), (65, 64))
            data["artifacts"] = [{"path": f"f{n}"} for n in range(128)]
            state.write_text(json.dumps(data))
            with self.assertRaises(context.ContextError) as caught:
                context.save_snapshot(project, "demo", summary)
            self.assertEqual(caught.exception.code, "INVALID_INPUT")
            self.assertIn("129 documents", str(caught.exception))
            self.assertIn("at most 128", str(caught.exception))
            summary["source_files"].append("f64")
            with self.assertRaises(context.ContextError) as caught:
                context.save_snapshot(project, "demo", summary)
            self.assertEqual(caught.exception.code, "INVALID_INPUT")

    def large_scope(self, directory, count):
        project = Path(directory)
        state = project / ".sdlc/state/demo.json"
        state.parent.mkdir(parents=True)
        (project / "src").mkdir()
        (project / "plan.md").write_text("plan")
        names = [f"src/module/with/a/long/path/file_{n:04d}.py" for n in range(count)]
        (project / "src/module/with/a/long/path").mkdir(parents=True)
        for name in names:
            (project / name).write_text(name)
        state.write_text(json.dumps({
            "schema_version": 1, "scope": "demo", "phase": "design", "source_files": names[count // 2:],
            "artifacts": [{"path": "plan.md", "contract": "feature-plan"}] + [
                {"path": name, "contract": "file"} for name in names[:count // 2]]}))
        return project, state, names, {
            "phase": "design", "task": None, "completed": [], "in_progress": [], "blockers": [],
            "decisions": [], "verification": [], "next_action": "review"}

    def test_a_scope_with_thousands_of_code_files_is_saved_and_checked(self):
        with tempfile.TemporaryDirectory() as directory:
            project, state, names, summary = self.large_scope(directory, 3000)
            saved = context.save_snapshot(project, "demo", summary)
            self.assertLess((project / saved["snapshot_path"]).stat().st_size, 131072)
            self.assertEqual(context.read_snapshot(project, "demo")["status"], "CURRENT")
            (project / names[7]).write_text("changed")
            (project / names[2999]).unlink()
            stale = context.read_snapshot(project, "demo")
            self.assertEqual((stale["status"], stale["changed_paths"]), ("STALE", [names[7], names[2999]]))
            (project / names[7]).write_text(names[7])
            (project / names[2999]).write_text(names[2999])
            self.assertEqual(context.read_snapshot(project, "demo")["status"], "CURRENT")
            state.write_text(state.read_text() + " ")
            self.assertEqual(context.read_snapshot(project, "demo")["changed_paths"],
                             [".sdlc/state/demo.json"])
            state.unlink()
            self.assertEqual(context.read_snapshot(project, "demo")["changed_paths"],
                             [".sdlc/state/demo.json"])

    def test_large_scope_output_stays_short_for_the_agent(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _, names, summary = self.large_scope(directory, 600)
            command = ["node", str(CLI), "context"]
            saved = subprocess.run([*command, "save", "demo", "--project", directory],
                                   input=json.dumps(summary), text=True, capture_output=True)
            self.assertEqual(saved.returncode, 0, saved.stderr)
            result = subprocess.run([*command, "read", "demo", "--project", directory],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertLess(len(result.stdout), 2000)
            self.assertEqual(json.loads(result.stdout)["snapshot"]["files"], {"count": 600})
            for name in names:
                (project / name).write_text("changed")
            result = subprocess.run([*command, "read", "demo", "--project", directory],
                                    text=True, capture_output=True)
            report = json.loads(result.stdout)
            self.assertEqual((result.returncode, report["changed_count"]), (3, 600))
            self.assertEqual(len(report["changed_paths"]), 50)

    def test_a_damaged_file_record_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            project, _, _, summary = self.large_scope(directory, 200)
            path = project / context.save_snapshot(project, "demo", summary)["snapshot_path"]
            snapshot = json.loads(path.read_text())
            for files in ({"count": 200, "digests": "00"}, {"count": True, "digests": "0" * 16},
                          {"count": 200, "digests": "z" * 3200}, {"count": 0, "digests": ""}, None):
                path.write_text(json.dumps({**snapshot, "files": files}))
                with self.subTest(files=files), self.assertRaises(context.ContextError) as caught:
                    context.read_snapshot(project, "demo")
                self.assertEqual(caught.exception.code, "INVALID_INPUT")

    def test_every_refusal_names_the_limit_or_field(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            good = {"schema_version": 1, "scope": "demo", "phase": "design", "artifacts": []}
            summary = {"phase": "design", "task": None, "completed": [], "in_progress": [],
                       "blockers": [], "decisions": [], "verification": [], "next_action": "review"}

            def message(data=good, **changes):
                state.write_text(json.dumps(data))
                with self.assertRaises(context.ContextError) as caught:
                    context.save_snapshot(project, "demo", {**summary, **changes})
                self.assertEqual(caught.exception.code, "INVALID_INPUT")
                return str(caught.exception)

            for expected, text in (
                    (("phase", "design", "planning"), message({**good, "phase": "planning"})),
                    (("scope", "demo"), message({**good, "scope": "other"})),
                    (("completed", "33", "32"), message(completed=["x"] * 33)),
                    (("source_files", "65", "64"), message(source_files=[f"f{n}" for n in range(65)])),
                    (("next_action", "empty"), message(next_action=" ")),
                    (("task", "2049", "2048"), message(task="x" * 2049)),
                    (("extra", "unknown"), message(extra=1)),
                    (("verification", "status"), message(
                        verification=[{"command": "x", "status": "OK", "evidence": None}])),
                    (("decisions", "rationale"), message(decisions=[{"decision": "x"}])),
            ):
                for word in expected:
                    self.assertIn(word, text)

    def test_size_errors_name_the_real_and_allowed_size(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_bytes(b" " * (context.STATE_LIMIT + 1))
            summary = {"phase": "design", "task": None, "completed": [], "in_progress": [],
                       "blockers": [], "decisions": [], "verification": [], "next_action": "review"}
            command = ["node", str(CLI), "context", "save", "demo", "--project", directory]
            result = subprocess.run(command, input=json.dumps(summary), text=True, capture_output=True)
            self.assertIn("state is larger than 8388608 bytes", json.loads(result.stderr)["message"])
            result = subprocess.run(command, input=" " * 40000, text=True, capture_output=True)
            self.assertIn("summary is larger than 32768 bytes", json.loads(result.stderr)["message"])

    def test_missing_tracked_file_is_named(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text(json.dumps({"schema_version": 1, "scope": "demo", "phase": "design",
                                         "artifacts": [{"path": "docs/gone.md"}]}))
            with self.assertRaises(context.ContextError) as caught:
                context.save_snapshot(Path(directory), "demo", {
                    "phase": "design", "task": None, "completed": [], "in_progress": [], "blockers": [],
                    "decisions": [], "verification": [], "next_action": "review"})
            self.assertEqual(caught.exception.code, "MISSING")
            self.assertIn("docs/gone.md", str(caught.exception))

    def test_snapshot_schema_and_size_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text('{"schema_version":1,"scope":"demo","phase":"design","artifacts":[]}')
            summary = {"phase": "design", "task": None, "completed": [], "in_progress": [],
                       "blockers": [], "decisions": [], "verification": [], "next_action": "review"}
            saved = context.save_snapshot(project, "demo", summary)
            path = project / saved["snapshot_path"]
            original = path.read_bytes()
            padded = original + b" " * (131072 - len(original))
            path.write_bytes(padded)
            self.assertEqual(context.read_snapshot(project, "demo")["status"], "CURRENT")
            path.write_bytes(padded + b" ")
            with self.assertRaises(context.ContextError) as caught:
                context.read_snapshot(project, "demo")
            self.assertEqual(caught.exception.code, "INVALID_INPUT")
            snapshot = json.loads(original)
            for key, value in (("schema_version", True), ("saved_at", "20261220T120000000000Z"),
                               ("repo", {"head": "NOT-A-HASH"}), ("fingerprints", {})):
                broken = dict(snapshot)
                broken[key] = value
                path.write_text(json.dumps(broken))
                with self.subTest(key=key), self.assertRaises(context.ContextError) as caught:
                    context.read_snapshot(project, "demo")
                self.assertEqual(caught.exception.code, "INVALID_INPUT")

    def test_invalid_unicode_pointer_returns_structured_error(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text(json.dumps({"schema_version": 1, "scope": "demo",
                                         "phase": "design", "artifacts": []}))
            summary = {"phase": "design", "task": None, "completed": [],
                       "in_progress": [], "blockers": [], "decisions": [],
                       "verification": [], "next_action": "review",
                       "source_files": ["\ud800"]}
            result = subprocess.run(["node", str(CLI), "context", "save", "demo",
                                     "--project", directory], input=json.dumps(summary),
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn(json.loads(result.stderr)["code"], ("INVALID_INPUT", "UNSAFE_PATH"))
            self.assertNotIn("Traceback", result.stderr)

    def test_general_summary_and_fingerprint_drift(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            (project / "artifact").write_text("original")
            (project / "decision").write_text("metadata")
            state.write_text(json.dumps({"schema_version": 1, "scope": "demo",
                                         "phase": "implementation",
                                         "artifacts": [{"path": "artifact"}]}))
            summary = {"phase": "implementation", "task": "TASK-002",
                       "completed": ["one"], "in_progress": [], "blockers": [],
                       "decisions": [{"decision": "yes", "rationale": "why", "source": "decision"}],
                       "verification": [{"command": "test", "status": "PASS", "evidence": None}],
                       "next_action": "review", "source_files": ["artifact"]}
            result = context.save_snapshot(project, "demo", summary, clock=lambda: datetime.datetime(
                2026, 12, 20, tzinfo=datetime.timezone.utc))
            self.assertEqual(result["snapshot_path"], ".sdlc/context/demo/20261220T000000000000Z.json")
            self.assertEqual(context.read_snapshot(project, "demo")["status"], "CURRENT")
            (project / "artifact").write_text("changed")
            self.assertEqual(context.read_snapshot(project, "demo"),
                             {"status": "STALE", "snapshot_path": result["snapshot_path"],
                              "changed_paths": ["artifact"]})

    def test_read_returns_saved_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text(json.dumps({"schema_version": 1, "scope": "demo",
                                         "phase": "design", "artifacts": []}))
            summary = {"phase": "design", "task": None, "completed": [],
                       "in_progress": [], "blockers": [], "decisions": [],
                       "verification": [], "next_action": "review"}
            saved = subprocess.run(
                ["node", str(CLI), "context", "save", "demo", "--project", directory],
                input=json.dumps(summary), text=True, capture_output=True)
            self.assertEqual(saved.returncode, 0, saved.stderr)
            result = subprocess.run(
                ["node", str(CLI), "context", "read", "demo", "--project", directory],
                text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            envelope = json.loads(result.stdout)
            self.assertEqual(envelope["status"], "CURRENT")
            self.assertEqual(envelope["snapshot"]["summary"], summary)

    def test_save_valid_summary_returns_saved(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / ".sdlc/state/demo.json"
            state.parent.mkdir(parents=True)
            state.write_text(json.dumps({"schema_version": 1, "scope": "demo",
                                         "phase": "design", "artifacts": []}))
            summary = {"phase": "design", "task": None, "completed": [],
                       "in_progress": [], "blockers": [], "decisions": [],
                       "verification": [], "next_action": "review"}
            result = subprocess.run(
                ["node", str(CLI), "context", "save", "demo", "--project", directory],
                input=json.dumps(summary), text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "SAVED")


SUMMARY = {"phase": "design", "task": None, "completed": [], "in_progress": [],
           "blockers": [], "decisions": [], "verification": [], "next_action": "review"}
FIXED = datetime.datetime(2026, 12, 20, 12, tzinfo=datetime.timezone.utc)


def make_project(directory):
    project = Path(directory)
    state = project / ".sdlc/state/demo.json"
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"schema_version": 1, "scope": "demo", "phase": "design", "artifacts": []}))
    return project


CHILD = """
import datetime, importlib.util, json, os, sys, time
from pathlib import Path
spec = importlib.util.spec_from_file_location("c", sys.argv[1]); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
project, ready, go, mode = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5]
summary = json.loads(sys.argv[6])
def publish(fd, temporary, final):
    ready.write_text("x")
    while not go.exists():
        time.sleep(0.01)
    c.publish_snapshot(fd, temporary, final)
clock = lambda: datetime.datetime(2026, 12, 20, 12, tzinfo=datetime.timezone.utc)
try:
    print(json.dumps(c.save_snapshot(project, "demo", summary, clock=clock, publish=publish)))
except c.ContextError as e:
    print(json.dumps({"status": "ERROR", "code": e.code, "exit": e.exit_code}))
"""


class PublicationTests(unittest.TestCase):
    def spawn(self, project, name, go, summary):
        ready = project.parent / f"{project.name}-{name}.ready"
        proc = subprocess.Popen(
            [sys.executable, "-c", CHILD, str(ROOT / ".sdlc-kit/scripts/context.py"), str(project),
             str(ready), str(go), "save", json.dumps(summary)],
            stdout=subprocess.PIPE, text=True)
        return proc, ready

    @staticmethod
    def wait(path):
        import time
        for _ in range(500):
            if path.exists():
                return
            time.sleep(0.01)
        raise AssertionError("child never reached publish seam")

    def test_same_timestamp_writers_exactly_one_wins_without_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            project = make_project(Path(directory) / "p")
            go = Path(directory) / "go"
            first = dict(SUMMARY, next_action="writer-one")
            second = dict(SUMMARY, next_action="writer-two")
            a, ra = self.spawn(project, "a", go, first)
            b, rb = self.spawn(project, "b", go, second)
            self.wait(ra); self.wait(rb)
            go.write_text("go")
            results = [json.loads(a.communicate()[0]), json.loads(b.communicate()[0])]
            saved = [r for r in results if r["status"] == "SAVED"]
            failed = [r for r in results if r["status"] == "ERROR"]
            self.assertEqual((len(saved), len(failed)), (1, 1), results)
            self.assertEqual((failed[0]["code"], failed[0]["exit"]), ("COLLISION", 4))
            final = project / ".sdlc/context/demo/20261220T120000000000Z.json"
            winner = json.loads(final.read_bytes())["summary"]["next_action"]
            self.assertIn(winner, {"writer-one", "writer-two"})
            self.assertEqual(context.read_snapshot(project, "demo")["snapshot"]["summary"]["next_action"], winner)

    def test_different_timestamps_both_succeed(self):
        with tempfile.TemporaryDirectory() as directory:
            project = make_project(directory)
            for second in (0, 1):
                clock = lambda s=second: FIXED + datetime.timedelta(seconds=s)
                context.save_snapshot(project, "demo", SUMMARY, clock=clock)
            names = sorted(p.name for p in (project / ".sdlc/context/demo").iterdir())
            self.assertEqual(names, ["20261220T120000000000Z.json", "20261220T120001000000Z.json"])

    def test_pre_link_fault_and_unsupported_publish_leave_no_final(self):
        for code, error in (("IO_ERROR", OSError(5, "boom")), ("ATOMIC_UNSUPPORTED", OSError(18, "xdev"))):
            with self.subTest(code=code), tempfile.TemporaryDirectory() as directory:
                project = make_project(directory)
                def publish(fd, temporary, final):
                    if code == "IO_ERROR":
                        raise context.ContextError("IO_ERROR", 4, "io error")
                    os.link = real
                    context.publish_snapshot(fd, temporary, final)
                real = os.link
                def broken(*a, **k):
                    raise OSError(18, "xdev")
                try:
                    if code == "ATOMIC_UNSUPPORTED":
                        os.link = broken
                    with self.assertRaises(context.ContextError) as caught:
                        context.save_snapshot(project, "demo", SUMMARY, clock=lambda: FIXED,
                                              publish=context.publish_snapshot if code == "ATOMIC_UNSUPPORTED" else publish)
                finally:
                    os.link = real
                self.assertEqual((caught.exception.code, caught.exception.exit_code), (code, 4))
                finals = [p for p in (project / ".sdlc/context/demo").iterdir() if not p.name.endswith(".tmp")]
                self.assertEqual(finals, [])

    def test_unlink_failure_after_link_keeps_complete_final(self):
        with tempfile.TemporaryDirectory() as directory:
            project = make_project(directory)
            def publish(fd, temporary, final):
                context.publish_snapshot(fd, temporary, final)
                (project / ".sdlc/context/demo" / temporary).unlink()  # makes the caller's unlink fail
            with self.assertRaises(context.ContextError) as caught:
                context.save_snapshot(project, "demo", SUMMARY, clock=lambda: FIXED, publish=publish)
            self.assertEqual((caught.exception.code, caught.exception.exit_code), ("IO_ERROR", 4))
            final = project / ".sdlc/context/demo/20261220T120000000000Z.json"
            self.assertEqual(json.loads(final.read_bytes())["summary"], SUMMARY)
            self.assertEqual(context.read_snapshot(project, "demo")["status"], "CURRENT")

    def test_real_process_termination_before_link_publishes_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            project = make_project(Path(directory) / "p")
            go = Path(directory) / "never"
            proc, ready = self.spawn(project, "k", go, SUMMARY)
            self.wait(ready)
            proc.kill(); proc.wait(); proc.stdout.close()
            target = project / ".sdlc/context/demo"
            self.assertEqual([p for p in target.iterdir() if not p.name.endswith(".tmp")], [])
            with self.assertRaises(context.ContextError) as caught:
                context.read_snapshot(project, "demo")
            self.assertEqual(caught.exception.code, "MISSING")


READER = """
import importlib.util, sys
from pathlib import Path
opened = []
sys.addaudithook(lambda e, a: opened.append(str(a[0])) if e == "open" and isinstance(a[0], (str, bytes)) else None)
spec = importlib.util.spec_from_file_location("c", sys.argv[1]); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
opened.clear()
result = c.read_snapshot(Path(sys.argv[2]), "demo")
print(result["status"], result["snapshot_path"])
print(chr(10).join(o for o in opened if o.endswith(".json")))
"""


class NewestOnlyTests(unittest.TestCase):
    def test_newest_by_filename_not_mtime_and_only_its_body_opened(self):
        with tempfile.TemporaryDirectory() as directory:
            project = make_project(directory)
            for second in (0, 1):
                context.save_snapshot(project, "demo", SUMMARY, clock=lambda s=second: FIXED + datetime.timedelta(seconds=s))
            target = project / ".sdlc/context/demo"
            old, new = target / "20261220T120000000000Z.json", target / "20261220T120001000000Z.json"
            os.utime(old, (4102444800, 4102444800)); os.utime(new, (1, 1))
            (target / ".junk.tmp").write_text("{")
            (target / "20261320T120002000000Z.json").write_text("{")
            (target / "notes.json").write_text("{")
            other = project / ".sdlc/context/other"
            other.mkdir(); (other / "20270101T000000000000Z.json").write_text("{")
            result = subprocess.run([sys.executable, "-c", READER, str(ROOT / ".sdlc-kit/scripts/context.py"), str(project)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            lines = result.stdout.splitlines()
            self.assertEqual(lines[0], "CURRENT .sdlc/context/demo/20261220T120001000000Z.json")
            bodies = lines[1:]
            self.assertTrue(any(b.endswith("20261220T120001000000Z.json") for b in bodies), bodies)
            self.assertFalse(any("20261220T120000000000Z" in b or "/other/" in b or "junk" in b
                                 or "20261320" in b or "notes.json" in b for b in bodies), bodies)

    def test_empty_scope_with_only_temp_or_nonconforming_is_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            project = make_project(directory)
            target = project / ".sdlc/context/demo"
            target.mkdir(parents=True)
            (target / ".x.tmp").write_text("{"); (target / "bad.json").write_text("{")
            with self.assertRaises(context.ContextError) as caught:
                context.read_snapshot(project, "demo")
            self.assertEqual((caught.exception.code, caught.exception.exit_code), ("MISSING", 2))



VALIDATE = importlib.util.spec_from_file_location("sdlc_validate", ROOT / ".sdlc-kit/scripts/validate.py")
validate = importlib.util.module_from_spec(VALIDATE)
VALIDATE.loader.exec_module(validate)


class ProtocolTests(unittest.TestCase):
    def read(self, path):
        return (ROOT / path).read_text()

    def test_shared_guidance_requires_checkin_and_safe_boundary_saves(self):
        workflow = self.read(".sdlc-kit/workflows/README.md")
        governance = self.read(".claude/skills/sdlc-governance/SKILL.md")
        resume = self.read(".sdlc-kit/references/governance-state.md")
        for name, text in (("workflow", workflow), ("governance", governance), ("resume", resume)):
            with self.subTest(name):
                self.assertIn("context read", text)
                self.assertIn("newest", text)
        for name, text in (("workflow", workflow), ("governance", governance)):
            with self.subTest(name + " save"):
                self.assertIn("context save", text)
                self.assertIn("safe boundary", text)
        for text in (workflow, resume):
            self.assertIn("bounded canonical discovery", text)
            self.assertIn("never approval", text)
            self.assertIn("STALE", text)

    def test_question_budget_limits_clarifications_but_keeps_phase_accept(self):
        workflow = self.read(".sdlc-kit/workflows/README.md")
        agents = self.read("AGENTS.md")
        self.assertIn("## Question budget", workflow)
        self.assertIn("never waives the phase", workflow)
        self.assertIn("Question budget", agents)
        self.assertIn("never waives the per-phase Accept gate", agents)
        self.assertIn("Two kinds of box", workflow)
        self.assertIn("never ask to approve code by hash", agents)

    def test_runtime_state_contract_describes_context_as_navigation_only(self):
        text = self.read(".sdlc-kit/contracts/runtime-state.md")
        self.assertIn(".sdlc/context/<scope>/", text)
        self.assertIn("navigation", text)

    def test_current_snapshot_claiming_accept_does_not_create_authority(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".sdlc-kit/contracts").mkdir(parents=True)
            (root / ".sdlc-kit/contracts/artifacts.json").write_text(json.dumps({
                "schema_version": 1,
                "contracts": {"brief": {"required_sections": ["Problem", "Acceptance criteria"],
                                        "required_metadata": ["id", "status", "dependencies", "traceability"],
                                        "requires_acceptance_criteria": True}}}))
            (root / "brief.md").write_text(
                "---\nid: DOC-001\nstatus: IN_REVIEW\ndependencies: []\ntraceability: []\n---\n"
                "# Brief\n## Problem\nA real user need.\n## Acceptance criteria\n- A user can act.\n")
            state = {"schema_version": 1, "scope": "demo", "workflow": "feature", "phase": "discovery",
                     "profile": "lightweight",
                     "artifacts": [{"id": "DOC-001", "path": "brief.md", "contract": "brief",
                                    "status": "IN_REVIEW", "dependencies": [], "traceability": []}],
                     "approvals": [], "required_evidence": [], "evidence": [], "requirements": [],
                     "test_cases": [], "tasks": [], "results": []}
            state_path = root / ".sdlc/state/demo.json"
            state_path.parent.mkdir(parents=True)
            state_path.write_text(json.dumps(state))
            before = state_path.read_bytes()
            summary = dict(SUMMARY, phase="discovery", next_action="proceed to the next phase",
                           decisions=[{"decision": "Phase accepted by the user", "rationale": "claimed in chat",
                                       "source": "brief.md"}])
            context.save_snapshot(root, "demo", summary, clock=lambda: FIXED)
            self.assertEqual(context.read_snapshot(root, "demo")["status"], "CURRENT")
            result = validate.validate_project(root, json.loads(state_path.read_text()))
            codes = {(c["code"], c["outcome"]) for c in result["checks"]}
            self.assertIn(("missing-approval", "BLOCKED"), codes)
            self.assertEqual(result["outcome"], "BLOCKED")
            self.assertEqual(state_path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
