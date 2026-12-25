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
        for phrase in ("once, when all slices are done", "test gate", "three failed fix attempts",
                       "does not rerun the gate",
                       "never repeat a passing command on unchanged code"):
            self.assertIn(phrase, text)

    def test_costly_checks_are_opt_in(self):
        text = flat(".sdlc-kit/workflows/README.md")
        for phrase in ("only when needed", "contended write", "only when the user asks"):
            self.assertIn(phrase, text)

    def test_sdlc_test_covers_flows_end_to_end_and_load_stays_light(self):
        text = flat(".sdlc-kit/workflows/README.md")
        for phrase in ("playwright", "every in-scope user story", "main flow and each important failure",
                       "one run", "five minutes", "ask once before installing"):
            self.assertIn(phrase, text)
        for name in ("workflows/commands/test.md", "workflows/phases/verification.md",
                     "workflows/phases/test-design.md", "workflows/phases/planning.md",
                     "templates/feature-review.md", "scripts/agent_rules.py"):
            body = flat(f".sdlc-kit/{name}")
            self.assertIn("e2e", body, name)
            self.assertIn("load", body, name)

    def test_phases_follow_the_same_policy(self):
        self.assertIn("test gate", flat(".sdlc-kit/workflows/commands/build.md"))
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
        for phrase in ("once when all slices are done", "Do not repeat a passing command"):
            self.assertIn(phrase, rules)

    def test_lean_does_not_lower_the_acceptance_floor(self):
        text = flat(".sdlc-kit/workflows/README.md")
        self.assertIn("### acceptance floor", text)
        for phrase in ("every in-scope requirement", "no skipped or weakened",
                       "start the real app and walk the main user flow once",
                       "authorization, money, contended writes and data migration",
                       "lost or wrong data", "not_run"):
            self.assertIn(phrase, text)
        for name in (".sdlc-kit/workflows/phases/verification.md",
                     ".sdlc-kit/workflows/phases/implementation.md"):
            self.assertIn("acceptance floor", flat(name), name)
        self.assertIn("walk the main user flow once", flat(".sdlc-kit/scripts/agent_rules.py"))


if __name__ == "__main__":
    unittest.main()
