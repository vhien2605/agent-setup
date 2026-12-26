"""Lean testing: focused tests while coding, one test gate, nothing repeated or shifted later."""

import importlib.util
from pathlib import Path
import unittest

REPO = Path(__file__).resolve().parents[1]


def flat(name):
    return " ".join((REPO / name).read_text().casefold().split())


class TestScopeRules(unittest.TestCase):
    def test_policy_has_one_gate_and_no_repeats(self):
        text = flat(".sdlc-kit/workflows/README.md")
        for phrase in ("test gate", "three failed fix attempts", "do not rerun it if it passed on the current",
                       "never repeat a passing command on unchanged code"):
            self.assertIn(phrase, text)

    def test_the_build_runs_the_tests_of_the_changed_code_and_a_compile(self):
        text = flat(".sdlc-kit/workflows/README.md")
        self.assertIn("unit and integration tests that cover the code just added or changed", text)
        self.assertIn("| nothing | the whole existing suite, e2e, load |", text)
        self.assertIn("never the whole suite, e2e or load tests, not after the last slice and not in the "
                      "background", text)
        for name in (".sdlc-kit/workflows/phases/implementation.md", ".sdlc-kit/workflows/commands/build.md",
                     ".sdlc-kit/workflows/commands/implement.md", ".sdlc-kit/workflows/phases/planning.md",
                     ".sdlc-kit/scripts/agent_rules.py",
                     ".claude/skills/sdlc-core-incremental-implementation/SKILL.md",
                     ".claude/skills/sdlc-core-test-driven-development/SKILL.md"):
            body = flat(name).replace('" "', "")
            self.assertIn("unit and integration tests", body, name)
            self.assertIn("/sdlc-test", body, name)
            for phrase in ("after the last slice run", "once, after the last slice",
                           "once when all slices are done", "full regression at the agreed"):
                self.assertNotIn(phrase, body, name)

    def test_the_policy_rests_on_the_upstream_skills(self):
        """The rules point at quoted sources; the kit only says which phase runs what."""
        text = flat(".sdlc-kit/references/testing.md")
        for phrase in ("follow the repository's test policy for when to run the full suite",
                       "report which focused checks ran and why the full suite was deferred",
                       "limit these to critical paths", "e2e tests, performance benchmarks"):
            self.assertIn(phrase, text)
        self.assertIn("single test files regularly", flat(".sdlc-kit/references/implementation.md"))
        self.assertIn("../references/testing.md", flat(".sdlc-kit/workflows/README.md"))

    def test_merging_waits_for_the_full_suite(self):
        for name in (".sdlc-kit/workflows/phases/implementation.md", ".sdlc-kit/scripts/agent_rules.py"):
            self.assertIn("after `/sdlc-test` passed", flat(name).replace('" "', ""), name)

    def test_costly_checks_are_opt_in(self):
        text = flat(".sdlc-kit/workflows/README.md")
        for phrase in ("only when needed", "contended write", "only when the user asks"):
            self.assertIn(phrase, text)

    def test_unit_and_integration_always_run_and_two_types_are_asked(self):
        text = flat(".sdlc-kit/workflows/README.md")
        for phrase in ("| `/sdlc-test` | all unit and integration tests, once | e2e with playwright, load |",
                       "one multi-select question", "estimated time", "is not asked about again",
                       "no answer means not chosen",
                       "main flow of each user story this change touches",
                       "one run", "five minutes", "not a pass"):
            self.assertIn(phrase, text)
        for phrase in ("each important failure branch of its flowchart", "every in-scope user story"):
            self.assertNotIn(phrase, text)

    def test_a_type_the_user_did_not_choose_must_not_run_in_any_phase(self):
        self.assertIn("must not run in any phase, not while building, reviewing or shipping, and not "
                      "in the background", flat(".sdlc-kit/workflows/README.md"))
        for name in ("workflows/commands/test.md", "workflows/commands/verify.md",
                     "workflows/phases/verification.md", "scripts/agent_rules.py"):
            self.assertIn("must not run", flat(f".sdlc-kit/{name}"), name)
        self.assertIn("never the whole suite, e2e or load tests here",
                      flat(".sdlc-kit/workflows/phases/implementation.md"))
        for phase in ("code-review", "security", "performance"):
            self.assertIn("never an e2e or load test the user did not choose",
                          flat(f".sdlc-kit/workflows/phases/{phase}.md"), phase)

    def test_nothing_forces_a_load_run_or_a_browser_run(self):
        for name in (".sdlc-kit/workflows/README.md",
                     ".sdlc-kit/workflows/commands/test.md", ".sdlc-kit/workflows/commands/verify.md",
                     ".sdlc-kit/workflows/phases/verification.md",
                     ".sdlc-kit/workflows/phases/implementation.md",
                     ".sdlc-kit/workflows/phases/test-design.md",
                     ".sdlc-kit/workflows/phases/planning.md", ".sdlc-kit/scripts/agent_rules.py",
                     ".claude/skills/sdlc-core-frontend-engineering/SKILL.md",
                     ".claude/skills/sdlc-core-verification/SKILL.md"):
            text = flat(name).replace('" "', "")
            for phrase in ("and one light load run", "add one light load tc", "the light load run happen",
                           "every in-scope user story", "important failure branch", "walk the main",
                           "write playwright tests"):
                self.assertNotIn(phrase, text, name)

    def test_phases_follow_the_same_policy(self):
        for name in ("commands/test.md", "commands/verify.md", "phases/verification.md"):
            self.assertIn("cite", flat(f".sdlc-kit/workflows/{name}"), name)
        for name in ("phases/implementation.md", "phases/planning.md", "phases/test-design.md"):
            self.assertIn("test scope", flat(f".sdlc-kit/workflows/{name}"), name)
        for phase in ("code-review", "security", "performance"):
            self.assertIn("reuse the verification evidence",
                          flat(f".sdlc-kit/workflows/phases/{phase}.md"), phase)

    def test_nothing_defers_heavy_work_to_verification(self):
        for name in (".sdlc-kit/workflows/README.md", ".sdlc-kit/scripts/agent_rules.py",
                     ".sdlc-kit/workflows/phases/implementation.md",
                     ".sdlc-kit/workflows/phases/planning.md",
                     ".claude/skills/sdlc-core-frontend-engineering/SKILL.md"):
            text = flat(name)
            for phrase in ("integration point", "belong to verification", "run in verification",
                           "go to verification"):
                self.assertNotIn(phrase, text, name)

    def test_agents_receive_the_rule(self):
        source = REPO / ".sdlc-kit/scripts/agent_rules.py"
        spec = importlib.util.spec_from_file_location("agent_rules_scope", source)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        rules = str(module._sdlc_rules())
        for phrase in ("only the unit and integration tests that cover the code just added or changed",
                       "Do not repeat a passing command"):
            self.assertIn(phrase, rules)

    def test_lean_does_not_lower_the_acceptance_floor(self):
        text = flat(".sdlc-kit/workflows/README.md")
        self.assertIn("### acceptance floor", text)
        for phrase in ("every in-scope requirement", "no skipped or weakened",
                       "integration tests show that the parts work together",
                       "nobody tried the running app",
                       "authorization, money, contended writes and data migration",
                       "lost or wrong data", "not_run"):
            self.assertIn(phrase, text)
        for name in (".sdlc-kit/workflows/phases/verification.md",
                     ".sdlc-kit/workflows/phases/implementation.md"):
            self.assertIn("acceptance floor", flat(name), name)
        self.assertIn("integration tests cover how the parts work together",
                      flat(".sdlc-kit/scripts/agent_rules.py"))


if __name__ == "__main__":
    unittest.main()
