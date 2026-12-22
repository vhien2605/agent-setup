"""Optional GitNexus code knowledge graph, refreshed after code phases."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".sdlc-kit/scripts/code_graph.py"
FAKE = """#!{python}
import json, os, sys
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps(sys.argv[1:]) + "\\n")
print("answer from graph")
sys.exit(int(os.environ.get("FAKE_EXIT", "0")))
"""


class GraphProject(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        base = Path(directory.name)
        self.project = base / "app"
        self.project.mkdir()
        self.log = base / "calls.log"
        self.fake = base / "gitnexus"
        self.fake.write_text(FAKE.format(python=sys.executable))
        self.fake.chmod(0o755)

    def run_graph(self, *args, binary=None, fail=0):
        env = {**os.environ, "SDLC_GITNEXUS": str(binary or self.fake),
               "FAKE_LOG": str(self.log), "FAKE_EXIT": str(fail)}
        return subprocess.run(["python3", str(SCRIPT), *args, "--project", str(self.project)],
                              text=True, capture_output=True, env=env)

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()]

class CodeGraphTests(GraphProject):
    def test_sync_indexes_without_git_and_never_injects_files(self):
        result = self.run_graph("sync")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout.splitlines()[-1])["status"], "UPDATED")
        self.assertEqual(self.calls(), [["analyze", str(self.project.resolve()), "--index-only", "--skip-git"]])

    def test_sync_in_a_git_project_keeps_incremental_updates(self):
        (self.project / ".git").mkdir()
        self.run_graph("sync")
        self.assertNotIn("--skip-git", self.calls()[0])
        self.assertIn("--index-only", self.calls()[0])

    def test_lookups_target_this_project(self):
        for action in ("query", "context", "impact"):
            result = self.run_graph(action, "UserService")
            self.assertIn("answer from graph", result.stdout)
        repo = str(self.project.resolve())
        self.assertEqual(self.calls(), [[a, "UserService", "--repo", repo]
                                        for a in ("query", "context", "impact")])

    def test_search_text_cannot_become_an_option(self):
        result = self.run_graph("query", "--", "--force")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.log.exists())

    def test_missing_gitnexus_is_reported_and_never_blocks(self):
        result = self.run_graph("sync", binary=self.project / "absent")
        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "UNAVAILABLE")
        self.assertIn("noncommercial", report["hint"])

    def test_failed_index_is_not_reported_as_updated(self):
        result = self.run_graph("sync", fail=1)
        self.assertEqual(result.returncode, 4)
        self.assertNotIn("UPDATED", result.stdout)

    def test_wiring(self):
        for name in ("phases/implementation.md", "phases/refactoring.md", "commands/setup.md",
                     "README.md"):
            self.assertIn("code_graph.py sync", (ROOT / ".sdlc-kit/workflows" / name).read_text(), name)
        self.assertIn(".sdlc-kit/scripts/code_graph.py",
                      json.loads((ROOT / "package.json").read_text())["files"])
        help_text = subprocess.run(["node", str(ROOT / ".sdlc-kit/bin/sdlc-kit.mjs"), "--help"],
                                   text=True, capture_output=True).stdout
        self.assertIn("code-graph", help_text)
        subprocess.run(["python3", str(ROOT / ".sdlc-kit/scripts/agent_rules.py"), "sync",
                        "--project", str(self.project)], check=True, capture_output=True)
        self.assertIn("code_graph.py impact", (self.project / "AGENTS.md").read_text())


class MandatoryGraphTests(GraphProject):
    """Once a project has a graph, code phases must consult it and keep it current."""

    def setUp(self):
        super().setUp()
        self.source = self.project / "app.py"
        self.source.write_text("def pay():\n    pass\n")

    def codes(self, phase="implementation", approvals=()):
        sys.path.insert(0, str(ROOT / "tests"))
        import test_validation as support
        state = {"phase": phase, "phase_artifacts": ["C"], "approvals": list(approvals),
                 "artifacts": [{"id": "C", "path": "app.py", "contract": "file"}]}
        checks = []
        support.validator().validate_code_graph(self.project, state, checks)
        return [c["code"] for c in checks if c["outcome"] == "FAIL"]

    def test_project_without_a_graph_is_not_gated(self):
        self.assertEqual(self.codes(), [])

    def test_code_written_without_reading_the_graph_fails_the_gate(self):
        self.run_graph("sync")
        self.assertEqual(self.codes(), ["code-graph-not-consulted"])
        self.run_graph("impact", "pay")
        self.assertEqual(self.codes(), [])

    def test_code_changed_after_the_last_sync_fails_the_gate(self):
        self.run_graph("sync")
        self.run_graph("impact", "pay")
        self.source.write_text("def pay():\n    return 1\n")
        self.assertEqual(self.codes(), ["stale-code-graph"])
        self.assertEqual(self.codes("design"), [])
        self.run_graph("sync")
        self.assertEqual(self.codes(), [])

    def test_lookup_from_an_earlier_checkpoint_does_not_count(self):
        self.run_graph("sync")
        self.run_graph("impact", "pay")
        earlier = {"decision": "Accept", "phase": "planning", "artifacts": {},
                   "timestamp": "2999-01-01T00:00:00Z"}
        self.assertEqual(self.codes(approvals=[earlier]), ["code-graph-not-consulted"])

    def test_failed_or_unavailable_lookup_does_not_count(self):
        self.run_graph("sync")
        self.run_graph("impact", "pay", fail=1)
        self.run_graph("impact", "pay", binary=self.project / "absent")
        self.assertEqual(self.codes(), ["code-graph-not-consulted"])

    def test_stop_hook_blocks_until_changed_code_is_indexed(self):
        def stop(active=False):
            result = subprocess.run(
                ["python3", str(ROOT / ".sdlc-kit/scripts/context_hook.py")], text=True,
                capture_output=True, input=json.dumps({"hook_event_name": "Stop",
                "cwd": str(self.project), "stop_hook_active": active}),
                env={**os.environ, "CLAUDE_PROJECT_DIR": str(self.project)})
            self.assertEqual(result.returncode, 0)
            return result.stdout

        self.assertEqual(stop(), "")
        self.run_graph("sync")
        self.assertEqual(stop(), "")
        (self.project / "new.py").write_text("def refund():\n    pass\n")
        self.assertIn("code_graph.py sync", json.loads(stop())["reason"])
        self.assertEqual(stop(active=True), "")

    def test_rules_are_stated_as_mandatory(self):
        subprocess.run(["python3", str(ROOT / ".sdlc-kit/scripts/agent_rules.py"), "sync",
                        "--project", str(self.project)], check=True, capture_output=True)
        self.assertIn("you MUST", (self.project / "AGENTS.md").read_text())
        for name in ("implementation", "refactoring"):
            self.assertIn("MUST", (ROOT / f".sdlc-kit/workflows/phases/{name}.md").read_text())


if __name__ == "__main__":
    unittest.main()
