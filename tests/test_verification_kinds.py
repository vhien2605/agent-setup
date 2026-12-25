"""`/sdlc-test` needs a real end-to-end result and a light load result, or a stated reason."""

from pathlib import Path
import tempfile
import unittest

import test_validation as support


class VerificationKindTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.module = support.validator()

    def kinds(self, section="Ran the gate.", phase="verification", name="08-review.md", current=None):
        (self.root / name).write_text(f"# Review\n\n## Test execution\n{section}\n")
        state = {"phase": phase, "artifacts": [{"id": "R", "path": name}], "approvals": []}
        if current is not None:
            state["phase_artifacts"] = current
        return self.module.verification_kinds(self.root, state)

    def test_feature_verification_requires_both(self):
        self.assertEqual(self.kinds(), {"e2e", "load"})

    def test_a_filled_reason_removes_only_that_kind(self):
        self.assertEqual(self.kinds("- Load: N/A — no endpoint changed, only a label."), {"e2e"})
        self.assertEqual(self.kinds("- E2E: N/A — library without a runnable app.\n"
                                    "- Load: N/A — library without a runnable app."), set())

    def test_an_empty_or_template_reason_does_not_count(self):
        for reason in ("- E2E: N/A", "- E2E: N/A — <reason>", "- E2E: N/A — TODO"):
            self.assertIn("e2e", self.kinds(reason), reason)

    def test_other_phases_and_hotfixes_are_not_affected(self):
        self.assertEqual(self.kinds(phase="code-review"), set())
        self.assertEqual(self.kinds(phase="implementation"), set())
        self.assertEqual(self.kinds(name="02-review.md"), set())
        self.assertEqual(self.kinds(current=[]), {"e2e", "load"})
        self.assertEqual(self.kinds(current=["OTHER"]), set())


class VerificationGateTests(unittest.TestCase):
    def setUp(self):
        self.fixture = support.ArtifactContractTests("runTest")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.wanted = {"e2e", "load"}

    def validate(self):
        module = support.validator()
        module.verification_kinds = lambda root, state: self.wanted
        return module.validate_project(self.fixture.root, self.fixture.state)

    def test_missing_results_block_the_checkpoint(self):
        self.fixture.accept()
        result = self.validate()
        missing = {c["message"] for c in result["checks"] if c["code"] == "missing-evidence"}
        self.assertEqual(missing, {"e2e", "load"})
        self.assertNotEqual(result["outcome"], "PASS")

    def test_a_failed_run_is_not_a_result(self):
        self.fixture.accept()
        self.fixture.state["evidence"] = [
            {"kind": "e2e", "command": "npx playwright test", "exit_code": 1}]
        codes = {(c["code"], c["message"]) for c in self.validate()["checks"]}
        self.assertIn(("failed-evidence", "e2e"), codes)


if __name__ == "__main__":
    unittest.main()
