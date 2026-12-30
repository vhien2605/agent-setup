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
if sys.argv[1] == "analyze" and os.environ.get("FAKE_FTS"):
    os.makedirs(os.path.join(sys.argv[2], ".gitnexus"), exist_ok=True)
    with open(os.path.join(sys.argv[2], ".gitnexus", "meta.json"), "w") as meta:
        json.dump({{"capabilities": {{"fts": {{"status": os.environ["FAKE_FTS"]}}}}}}, meta)
print(os.environ.get("FAKE_OUTPUT", "answer from graph"))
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
        if os.name == "nt":  # npm installs a batch launcher there
            launcher = base / "gitnexus.cmd"
            launcher.write_text(f'@"{sys.executable}" "{self.fake}" %*\n')
            self.fake = launcher
        self.choose("enabled")

    def choose(self, value):
        settings = self.project / ".sdlc/settings.json"
        settings.parent.mkdir(exist_ok=True)
        settings.write_text(json.dumps({"schema_version": 1, "code_graph": value}))

    def run_graph(self, *args, binary=None, fail=0, extra=None):
        env = {**os.environ, **(extra or {}), "SDLC_GITNEXUS": str(binary or self.fake),
               "FAKE_LOG": str(self.log), "FAKE_EXIT": str(fail)}
        return subprocess.run([sys.executable, str(SCRIPT), *args, "--project", str(self.project)],
                              text=True, capture_output=True, env=env)

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()]

WARNING = "FTS extension failed to load — keyword search degraded; run analyze --repair-fts"
EMPTY = json.dumps({"processes": [], "process_symbols": [], "definitions": [], "warning": WARNING})
FOUND = json.dumps({"definitions": [{"name": "Order"}], "warning": WARNING})


class MissingSearchExtensionTests(GraphProject):
    def lookups(self):
        return json.loads((self.project / ".sdlc/code-graph.json").read_text())["lookups"]

    def test_sync_without_keyword_search_is_degraded_but_still_indexed(self):
        result = self.run_graph("sync", extra={"FAKE_FTS": "unavailable"})
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout.splitlines()[-1])
        self.assertEqual(report["status"], "DEGRADED")
        self.assertIn("--repair-fts", report["fix"])
        self.assertIn("context", report["fix"])
        self.assertEqual(self.lookups(), [])

    def test_sync_with_keyword_search_stays_updated(self):
        result = self.run_graph("sync", extra={"FAKE_FTS": "available"})
        self.assertEqual(json.loads(result.stdout.splitlines()[-1])["status"], "UPDATED")

    def test_empty_degraded_query_is_not_a_lookup(self):
        self.run_graph("sync")
        result = self.run_graph("query", "order", extra={"FAKE_OUTPUT": EMPTY})
        self.assertIn("keyword search degraded", result.stdout)
        self.assertIn("DEGRADED", result.stderr)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(self.lookups(), [])

    def test_degraded_query_with_results_still_counts(self):
        self.run_graph("sync")
        self.run_graph("query", "order", extra={"FAKE_OUTPUT": FOUND})
        self.assertEqual([item["action"] for item in self.lookups()], ["query"])

    def test_context_does_not_depend_on_keyword_search(self):
        self.run_graph("sync", extra={"FAKE_FTS": "unavailable"})
        self.run_graph("context", "Order")
        self.assertEqual([item["action"] for item in self.lookups()], ["context"])

    def test_install_hint_covers_a_prefix_without_root(self):
        result = self.run_graph("sync", binary=self.project / "absent")
        self.assertIn("--prefix ~/.local", json.loads(result.stdout)["hint"])

    def test_instructions_require_saying_when_the_graph_is_absent(self):
        setup = (ROOT / ".sdlc-kit/workflows/commands/setup.md").read_text()
        for word in ("UNDECIDED", "DISABLED", "UNAVAILABLE", "DEGRADED", "PolyForm",
                     "code_graph.py enable --accept-license", "code_graph.py disable"):
            self.assertIn(word, setup)
        rules = (ROOT / ".sdlc-kit/scripts/agent_rules.py").read_text()
        self.assertIn("UNAVAILABLE", rules)
        self.assertIn("DISABLED", rules)


class ChoiceTests(GraphProject):
    """GitNexus is noncommercial, so it only runs in projects where the user turned it on."""

    def setUp(self):
        super().setUp()
        (self.project / ".sdlc/settings.json").unlink()

    def setting(self):
        path = self.project / ".sdlc/settings.json"
        return json.loads(path.read_text())["code_graph"] if path.exists() else None

    def report(self, result):
        return json.loads(result.stdout.splitlines()[-1])

    def test_nothing_runs_before_the_user_chose(self):
        for action in (["sync"], ["impact", "pay"]):
            result = self.run_graph(*action)
            self.assertEqual((result.returncode, self.report(result)["status"]), (0, "UNDECIDED"))
        self.assertIn("PolyForm Noncommercial", result.stdout)
        self.assertFalse(self.log.exists())
        self.assertIsNone(self.setting())

    def test_disabled_is_final_and_quiet(self):
        result = self.run_graph("disable")
        self.assertEqual((result.returncode, self.report(result)["status"]), (0, "DISABLED"))
        for action in (["sync"], ["query", "pay"], ["status"]):
            result = self.run_graph(*action)
            self.assertEqual((result.returncode, json.loads(result.stdout)), (0, {"status": "DISABLED"}))
        self.assertFalse(self.log.exists())

    def test_enable_shows_the_license_and_needs_acceptance(self):
        result = self.run_graph("enable")
        self.assertEqual(result.returncode, 2)
        for word in ("PolyForm Noncommercial 1.0.0", "commercial", "--accept-license"):
            self.assertIn(word, result.stdout + result.stderr)
        self.assertIsNone(self.setting())
        result = self.run_graph("enable", "--accept-license")
        self.assertEqual((result.returncode, self.report(result)["status"]), (0, "ENABLED"), result.stderr)
        self.assertEqual(self.setting(), "enabled")
        self.assertEqual(self.report(self.run_graph("sync"))["status"], "UPDATED")

    def fake_npm(self, script):
        folder = self.project.parent / "bin"
        folder.mkdir(exist_ok=True)
        npm = folder / "npm"
        npm.write_text(f"#!/bin/sh\necho \"$@\" >> {self.project.parent}/npm.log\n{script}\n")
        npm.chmod(0o755)
        home = self.project.parent / "home"
        home.mkdir(exist_ok=True)
        return {"PATH": f"{folder}:{os.environ['PATH']}", "HOME": str(home)}

    def run_without_gitnexus(self, *args, env):
        merged = {**os.environ, **env}
        merged.pop("SDLC_GITNEXUS", None)
        return subprocess.run([sys.executable, str(SCRIPT), *args, "--project", str(self.project)],
                              text=True, capture_output=True, env=merged, stdin=subprocess.DEVNULL)

    @unittest.skipIf(os.name == "nt", "the fake npm is a shell script")
    def test_enable_installs_for_this_user_only_when_missing(self):
        env = self.fake_npm(f'mkdir -p "$HOME/.local/bin" && cp {self.fake} "$HOME/.local/bin/gitnexus"')
        env["PATH"] = f"{env['PATH'].split(':')[0]}:/usr/bin:/bin"
        result = self.run_without_gitnexus("enable", "--accept-license", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.project.parent / "npm.log").read_text().strip(),
                         f"install --global --prefix {env['HOME']}/.local gitnexus@1.6.12")
        self.assertEqual(self.setting(), "enabled")
        again = self.run_without_gitnexus("enable", "--accept-license", env=env)
        self.assertEqual(again.returncode, 0)
        self.assertEqual(len((self.project.parent / "npm.log").read_text().splitlines()), 1)

    @unittest.skipIf(os.name == "nt", "the fake npm is a shell script")
    def test_failed_install_does_not_enable(self):
        env = self.fake_npm("exit 1")
        env["PATH"] = f"{env['PATH'].split(':')[0]}:/usr/bin:/bin"
        result = self.run_without_gitnexus("enable", "--accept-license", env=env)
        self.assertEqual(result.returncode, 4)
        self.assertIsNone(self.setting())

    def test_disabling_lifts_the_gate_and_the_hook(self):
        (self.project / "app.py").write_text("x = 1\n")
        self.choose("enabled")
        self.run_graph("sync")
        (self.project / "app.py").write_text("x = 2\n")
        sys.path.insert(0, str(ROOT / "tests"))
        import test_validation as support
        state = {"phase": "implementation", "phase_artifacts": ["C"], "approvals": [],
                 "artifacts": [{"id": "C", "path": "app.py", "contract": "file"}]}
        module = support.validator().sibling("code_graph")
        self.assertTrue(module.gate(self.project, state))
        self.assertTrue(module.changed_since_sync(self.project))
        self.run_graph("disable")
        self.assertEqual(module.gate(self.project, state), [])
        self.assertEqual(module.changed_since_sync(self.project), [])

    def test_a_project_that_already_uses_the_graph_stays_enabled(self):
        self.choose("enabled")
        self.run_graph("sync")
        (self.project / ".sdlc/settings.json").unlink()
        self.assertEqual(self.report(self.run_graph("status"))["status"], "ENABLED")
        self.assertEqual(self.report(self.run_graph("sync"))["status"], "UPDATED")

    def test_other_settings_survive(self):
        self.choose("enabled")
        path = self.project / ".sdlc/settings.json"
        path.write_text(json.dumps({"schema_version": 1, "code_graph": "enabled", "other": 5}))
        self.run_graph("disable")
        self.assertEqual(json.loads(path.read_text()), {"schema_version": 1, "code_graph": "disabled",
                                                        "other": 5})

    def answer(self, text):
        """Run `choose` on a real terminal and type an answer."""
        import pty
        parent, child = pty.openpty()
        env = {**os.environ, "SDLC_GITNEXUS": str(self.fake), "FAKE_LOG": str(self.log)}
        env.pop("CI", None)
        process = subprocess.Popen([sys.executable, str(SCRIPT), "choose", "--project", str(self.project)],
                                   stdin=child, stdout=child, stderr=child, env=env)
        os.close(child)
        os.write(parent, text)
        output = b""
        while True:
            try:
                chunk = os.read(parent, 4096)
            except OSError:
                break
            if not chunk:
                break
            output += chunk
        os.close(parent)
        return process.wait(timeout=20), output.decode()

    @unittest.skipIf(os.name == "nt", "needs a pseudo-terminal")
    def test_the_prompt_records_yes_no_and_the_default(self):
        for typed, expected in ((b"y\n", "enabled"), (b"n\n", "disabled"), (b"\n", "disabled")):
            code, output = self.answer(typed)
            self.assertEqual((code, self.setting()), (0, expected), output)
            self.assertIn("PolyForm Noncommercial 1.0.0", output)
            self.assertIn("[y/N]", output)

    @unittest.skipIf(os.name == "nt", "needs a pseudo-terminal")
    def test_no_answer_leaves_it_off_and_undecided(self):
        self.assertEqual(self.answer(b"\x04")[0], 0)
        self.assertIsNone(self.setting())
        result = self.run_graph("choose")
        self.assertEqual((result.returncode, self.report(result)["status"]), (0, "UNDECIDED"))
        self.assertIsNone(self.setting())

    def test_a_damaged_setting_is_an_error_not_a_yes(self):
        for text in ("{", "[]", '{"schema_version": 1, "code_graph": "maybe"}'):
            (self.project / ".sdlc/settings.json").write_text(text)
            result = self.run_graph("sync")
            self.assertEqual(result.returncode, 4, text)
            self.assertFalse(self.log.exists())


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
        subprocess.run([sys.executable, str(ROOT / ".sdlc-kit/scripts/agent_rules.py"), "sync",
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
                [sys.executable, str(ROOT / ".sdlc-kit/scripts/context_hook.py")], text=True,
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
        subprocess.run([sys.executable, str(ROOT / ".sdlc-kit/scripts/agent_rules.py"), "sync",
                        "--project", str(self.project)], check=True, capture_output=True)
        self.assertIn("you MUST", (self.project / "AGENTS.md").read_text())
        for name in ("implementation", "refactoring"):
            self.assertIn("MUST", (ROOT / f".sdlc-kit/workflows/phases/{name}.md").read_text())


if __name__ == "__main__":
    unittest.main()
