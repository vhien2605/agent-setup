"""Build and refactoring work happens on a task branch when the project uses git."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import test_validation as support

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".sdlc-kit/scripts/git_branch.py"


class TaskBranchTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.project = Path(directory.name)

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.project), "-c", "user.name=t",
                               "-c", "user.email=t@example.invalid", *args],
                              text=True, capture_output=True, check=True).stdout.strip()

    def init(self):
        self.git("init", "-q", "-b", "main")

    def run_script(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args, "--project", str(self.project)],
                              text=True, capture_output=True)

    def codes(self, phase="implementation", workflow="sdlc-build", path="app.py"):
        state = {"phase": phase, "workflow": workflow, "artifacts": [{"id": "C", "path": path}]}
        checks = []
        support.validator().validate_task_branch(self.project, state, checks)
        return [c["code"] for c in checks if c["outcome"] == "FAIL"]

    def test_without_git_work_happens_directly(self):
        self.assertEqual(self.codes(), [])
        result = self.run_script("start", "payment-retry")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "NO_GIT")
        self.assertFalse((self.project / ".git").exists())

    def test_build_on_main_fails_until_a_task_branch_is_started(self):
        self.init()
        self.assertEqual(self.codes(), ["not-on-task-branch"])
        (self.project / "draft.py").write_text("x = 1\n")
        result = self.run_script("start", "payment-retry")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git("symbolic-ref", "--short", "HEAD"), "feat/payment-retry")
        self.assertTrue((self.project / "draft.py").is_file())
        self.assertEqual(self.codes(), [])

    def test_only_build_phases_are_gated(self):
        self.init()
        self.assertEqual(self.codes("design"), [])
        self.assertEqual(self.codes("refactoring", "sdlc-refactor"), ["not-on-task-branch"])

    def test_an_already_accepted_checkpoint_is_not_judged_retroactively(self):
        self.init()
        source = self.project / "app.py"
        source.write_text("x = 1\n")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        state = {"phase": "implementation", "workflow": "sdlc-build", "phase_artifacts": ["C"],
                 "artifacts": [{"id": "C", "path": "app.py", "contract": "file"}],
                 "approvals": [{"decision": "Accept", "phase": "implementation",
                                "artifacts": {"C": digest}}]}

        def codes():
            checks = []
            support.validator().validate_task_branch(self.project, state, checks)
            return [c["code"] for c in checks]

        self.assertEqual(codes(), [])
        source.write_text("x = 2\n")
        self.assertEqual(codes(), ["not-on-task-branch"])
        source.write_text("x = 1\n")
        for broken in ({"decision": "Reject"}, {"phase": "planning"}, {"artifacts": {}}):
            original = dict(state["approvals"][0])
            state["approvals"][0].update(broken)
            self.assertEqual(codes(), ["not-on-task-branch"], broken)
            state["approvals"][0] = original

    def test_prefix_must_fit_the_task(self):
        self.init()
        self.git("switch", "-q", "-c", "feat/x")
        self.assertEqual(self.codes(workflow="sdlc-hotfix"), ["not-on-task-branch"])
        self.assertEqual(self.codes(path="docs/hotfixes/x/01-analysis.md"), ["not-on-task-branch"])
        self.git("switch", "-q", "-c", "fix/x")
        self.assertEqual(self.codes(workflow="sdlc-hotfix"), [])
        self.assertEqual(self.codes(workflow="sdlc-feature"), ["not-on-task-branch"])

    def test_start_picks_the_type_and_reuses_an_existing_branch(self):
        self.init()
        self.git("commit", "-q", "--allow-empty", "-m", "base")
        self.assertEqual(json.loads(self.run_script("start", "crash", "--type", "fix").stdout)["branch"],
                         "fix/crash")
        again = json.loads(self.run_script("start", "crash", "--type", "fix").stdout)
        self.assertEqual(again["status"], "CURRENT")
        self.git("switch", "-q", "main")
        back = json.loads(self.run_script("start", "crash", "--type", "fix").stdout)
        self.assertEqual((back["status"], back["branch"]), ("SWITCHED", "fix/crash"))

    def test_check_reports_main_and_detached_head(self):
        self.init()
        self.assertEqual(self.run_script("check").returncode, 3)
        self.git("commit", "-q", "--allow-empty", "-m", "base")
        self.git("switch", "-q", "--detach")
        self.assertEqual(self.run_script("check").returncode, 3)
        self.assertEqual(self.codes(), ["not-on-task-branch"])

    def test_bad_scope_or_type_changes_nothing(self):
        self.init()
        for args in (["start", "../x"], ["start", "x", "--type", "main"], ["start"]):
            self.assertNotEqual(self.run_script(*args).returncode, 0)
        self.assertEqual(self.git("symbolic-ref", "--short", "HEAD"), "main")

    def test_wiring(self):
        for name in ("phases/implementation.md", "phases/refactoring.md", "README.md"):
            self.assertIn("git_branch.py start", (ROOT / ".sdlc-kit/workflows" / name).read_text(), name)
        self.assertIn(".sdlc-kit/scripts/git_branch.py",
                      json.loads((ROOT / "package.json").read_text())["files"])
        self.init()
        subprocess.run([sys.executable, str(ROOT / ".sdlc-kit/scripts/agent_rules.py"), "sync",
                        "--project", str(self.project)], check=True, capture_output=True)
        self.assertIn("git_branch.py start", (self.project / "AGENTS.md").read_text())


class RemoteFlowTests(unittest.TestCase):
    """Branch, code, test, push the branch, and merge once the user says so."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        base = Path(directory.name)
        self.remote, self.project = base / "origin.git", base / "app"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.remote)], check=True)
        subprocess.run(["git", "clone", "-q", str(self.remote), str(self.project)],
                       check=True, capture_output=True)
        for key, value in (("user.name", "t"), ("user.email", "t@example.invalid")):
            self.git("config", key, value)
        self.git("switch", "-q", "-c", "main")
        self.commit("README.md", "base")
        self.git("push", "-q", "-u", "origin", "main")

    def git(self, *args, where=None):
        return subprocess.run(["git", "-C", str(where or self.project), *args],
                              text=True, capture_output=True, check=True).stdout.strip()

    def commit(self, name, text):
        (self.project / name).write_text(text + "\n")
        self.git("add", name)
        self.git("commit", "-q", "-m", name)

    def run_script(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args, "--project", str(self.project)],
                              text=True, capture_output=True)

    def codes(self):
        state = {"phase": "implementation", "workflow": "sdlc-build", "phase_artifacts": ["C"],
                 "artifacts": [{"id": "C", "path": "app.py", "contract": "file"}], "approvals": []}
        checks = []
        support.validator().validate_task_branch(self.project, state, checks)
        return [c["code"] for c in checks]

    def test_code_must_be_committed_and_pushed_on_the_task_branch(self):
        self.run_script("start", "pay")
        (self.project / "app.py").write_text("x = 1\n")
        self.assertEqual(self.codes(), ["not-pushed"])
        self.commit("app.py", "x = 1")
        self.assertEqual(self.codes(), ["not-pushed"])
        pushed = self.run_script("push")
        self.assertEqual(pushed.returncode, 0, pushed.stderr)
        self.assertEqual(self.git("rev-parse", "feat/pay", where=self.remote),
                         self.git("rev-parse", "HEAD"))
        self.assertEqual(self.codes(), [])
        (self.project / "app.py").write_text("x = 2\n")
        self.assertEqual(self.codes(), ["not-pushed"])

    def test_push_refuses_the_default_branch(self):
        self.commit("app.py", "x = 1")
        self.assertNotEqual(self.run_script("push").returncode, 0)
        self.assertNotEqual(self.git("rev-parse", "main", where=self.remote),
                            self.git("rev-parse", "HEAD"))
        self.assertEqual(self.codes(), ["not-pushed"])

    def test_merge_needs_the_users_ok_and_still_passes_afterwards(self):
        self.run_script("start", "pay")
        self.commit("app.py", "x = 1")
        self.assertNotEqual(self.run_script("merge", "--user-approved").returncode, 0)
        self.run_script("push")
        self.assertNotEqual(self.run_script("merge").returncode, 0)
        self.assertEqual(self.git("symbolic-ref", "--short", "HEAD"), "feat/pay")
        merged = self.run_script("merge", "--user-approved")
        self.assertEqual(merged.returncode, 0, merged.stderr)
        self.assertEqual(self.git("symbolic-ref", "--short", "HEAD"), "main")
        self.assertEqual(self.git("rev-parse", "main", where=self.remote), self.git("rev-parse", "HEAD"))
        self.assertEqual(self.git("show", "main:app.py", where=self.remote), "x = 1")
        self.assertEqual(self.git("rev-parse", "feat/pay", where=self.remote),
                         self.git("rev-parse", "HEAD^2"))
        self.assertEqual(self.codes(), [])

    def test_merge_conflict_is_aborted_and_reported(self):
        self.run_script("start", "pay")
        self.commit("app.py", "branch")
        self.run_script("push")
        self.git("switch", "-q", "main")
        self.commit("app.py", "main moved")
        self.git("push", "-q", "origin", "main")
        self.git("switch", "-q", "feat/pay")
        before = self.git("rev-parse", "main", where=self.remote)
        result = self.run_script("merge", "--user-approved")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.git("rev-parse", "main", where=self.remote), before)
        self.assertEqual(self.git("symbolic-ref", "--short", "HEAD"), "feat/pay")
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_rules_describe_the_whole_flow(self):
        subprocess.run([sys.executable, str(ROOT / ".sdlc-kit/scripts/agent_rules.py"), "sync",
                        "--project", str(self.project)], check=True, capture_output=True)
        text = (self.project / "AGENTS.md").read_text()
        for expected in ("git_branch.py push", "git_branch.py merge --user-approved"):
            self.assertIn(expected, text)
        for name in ("phases/implementation.md", "phases/refactoring.md", "README.md"):
            content = (ROOT / ".sdlc-kit/workflows" / name).read_text()
            self.assertIn("git_branch.py push", content, name)
            self.assertIn("git_branch.py merge", content, name)


if __name__ == "__main__":
    unittest.main()
