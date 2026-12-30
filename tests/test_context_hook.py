"""Opt-in Claude Code session hooks that surface and nudge context snapshots."""

import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".sdlc-kit/scripts/context_hook.py"
CONTEXT = ROOT / ".sdlc-kit/scripts/context.py"
SUMMARY = {"phase": "design", "task": None, "completed": [], "in_progress": [],
           "blockers": [], "decisions": [], "verification": [],
           "next_action": "continue the design slice"}


def project(directory):
    root = Path(directory)
    state = root / ".sdlc/state/demo.json"
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"schema_version": 1, "scope": "demo", "phase": "design", "artifacts": []}))
    return root


def run_hook(root, event, **extra):
    payload = {"hook_event_name": event, "cwd": str(root), **extra}
    return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), text=True,
                          capture_output=True, env={**os.environ, "CLAUDE_PROJECT_DIR": str(root)})


def save(root):
    return subprocess.run([sys.executable, str(CONTEXT), "save", "demo", "--project", str(root)],
                          input=json.dumps(SUMMARY), text=True, capture_output=True, check=True)


def listing(root):
    return sorted((str(p.relative_to(root)), p.stat().st_mtime_ns) for p in root.rglob("*"))


class SessionStartTests(unittest.TestCase):
    def context(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        out = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "SessionStart")
        return out["additionalContext"]

    def test_current_snapshot_is_surfaced_as_navigation_not_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            root = project(directory)
            save(root)
            text = self.context(run_hook(root, "SessionStart", source="resume"))
            self.assertIn("CURRENT", text)
            self.assertIn("continue the design slice", text)
            self.assertIn("not approval", text)
            self.assertIn("validate.py", text)

    def test_a_long_list_of_changed_files_is_shortened(self):
        with tempfile.TemporaryDirectory() as directory:
            root = project(directory)
            names = [f"file_{n:03d}.py" for n in range(200)]
            for name in names:
                (root / name).write_text("x")
            (root / ".sdlc/state/demo.json").write_text(json.dumps(
                {"schema_version": 1, "scope": "demo", "phase": "design", "artifacts": [],
                 "source_files": names}))
            save(root)
            for name in names:
                (root / name).write_text("y")
            text = self.context(run_hook(root, "SessionStart", source="resume"))
            self.assertIn("file_000.py", text)
            self.assertIn("and 180 more", text)
            self.assertNotIn("file_199.py", text)

    def test_stale_snapshot_lists_changed_paths_and_demands_revalidation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = project(directory)
            save(root)
            (root / ".sdlc/state/demo.json").write_text(json.dumps(
                {"schema_version": 1, "scope": "demo", "phase": "design", "artifacts": [], "x": 1}))
            text = self.context(run_hook(root, "SessionStart", source="startup"))
            self.assertIn("STALE", text)
            self.assertIn(".sdlc/state/demo.json", text)
            self.assertNotIn("continue the design slice", text)

    def test_missing_snapshot_points_to_bounded_canonical_discovery(self):
        with tempfile.TemporaryDirectory() as directory:
            root = project(directory)
            text = self.context(run_hook(root, "SessionStart", source="startup"))
            self.assertIn("bounded canonical discovery", text)

    def test_no_sdlc_scope_is_silent(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_hook(Path(directory), "SessionStart", source="startup")
            self.assertEqual((result.returncode, result.stdout.strip()), (0, ""))

    def test_malformed_input_never_breaks_the_session(self):
        result = subprocess.run([sys.executable, str(HOOK)], input="{not json", text=True, capture_output=True)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, ""))

    def test_hook_is_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = project(directory)
            save(root)
            before = listing(root)
            run_hook(root, "SessionStart", source="resume")
            run_hook(root, "Stop")
            self.assertEqual(listing(root), before)


class StopTests(unittest.TestCase):
    def test_unsaved_state_blocks_stop_once_with_a_save_reminder(self):
        with tempfile.TemporaryDirectory() as directory:
            root = project(directory)
            result = run_hook(root, "Stop", stop_hook_active=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            decision = json.loads(result.stdout)
            self.assertEqual(decision["decision"], "block")
            self.assertIn("context.py save demo", decision["reason"])
            again = run_hook(root, "Stop", stop_hook_active=True)
            self.assertEqual((again.returncode, again.stdout.strip()), (0, ""))

    def test_changed_state_after_save_blocks_but_current_snapshot_does_not(self):
        with tempfile.TemporaryDirectory() as directory:
            root = project(directory)
            save(root)
            self.assertEqual(run_hook(root, "Stop").stdout.strip(), "")
            (root / ".sdlc/state/demo.json").write_text(json.dumps(
                {"schema_version": 1, "scope": "demo", "phase": "design", "artifacts": [], "x": 2}))
            self.assertEqual(json.loads(run_hook(root, "Stop").stdout)["decision"], "block")

    def test_no_sdlc_scope_never_blocks_stop(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_hook(Path(directory), "Stop")
            self.assertEqual((result.returncode, result.stdout.strip()), (0, ""))


if __name__ == "__main__":
    unittest.main()
