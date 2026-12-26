"""`/sdlc-test` runs the test types the user chose; a type left out is recorded, never a pass."""

import json
from pathlib import Path
import tempfile
import unittest

import scope_fixture
import test_validation as support

SKIP = 'NOT_RUN — user\'s choice: "chỉ chạy luồng chính"'


class VerificationKindTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.module = support.validator()

    def state(self, section="Ran the gate.", phase="verification", name="08-review.md", current=None,
              evidence=()):
        (self.root / name).write_text(f"# Review\n\n## Test execution\n{section}\n")
        state = {"phase": phase, "artifacts": [{"id": "R", "path": name}], "approvals": [],
                 "evidence": list(evidence)}
        if current is not None:
            state["phase_artifacts"] = current
        return state

    def kinds(self, *args, **kwargs):
        return self.module.verification_kinds(self.root, self.state(*args, **kwargs))

    def left_out(self, *args, **kwargs):
        return self.module.left_out(self.root, self.state(*args, **kwargs))

    def test_a_feature_states_what_happened_to_each_type(self):
        self.assertEqual(self.kinds(), {"e2e", "load"})

    def test_a_filled_reason_removes_only_that_kind(self):
        self.assertEqual(self.kinds("- Load: N/A — no endpoint changed, only a label."), {"e2e"})
        self.assertEqual(self.kinds("- E2E: N/A — library without a runnable app.\n"
                                    "- Load: N/A — library without a runnable app."), set())

    def test_the_users_choice_removes_only_that_kind(self):
        self.assertEqual(self.kinds(f"- Load: {SKIP}"), {"e2e"})
        self.assertEqual(self.kinds(f"- E2E: {SKIP}\n- Load: `NOT_RUN` - not chosen"), set())

    def test_an_empty_or_template_reason_does_not_count(self):
        for reason in ("N/A", "N/A — <reason>", "N/A — TODO", "NOT_RUN", "NOT_RUN — <the user's answer>",
                       "NOT_RUN — TODO"):
            self.assertIn("e2e", self.kinds(f"- E2E: {reason}"), reason)
            self.assertEqual(self.left_out(f"- E2E: {reason}"), {}, reason)

    def test_other_phases_and_hotfixes_are_not_affected(self):
        self.assertEqual(self.kinds(phase="code-review"), set())
        self.assertEqual(self.kinds(phase="implementation"), set())
        self.assertEqual(self.kinds(name="02-review.md"), set())
        self.assertEqual(self.kinds(current=[]), {"e2e", "load"})
        self.assertEqual(self.kinds(current=["OTHER"]), set())

    def test_the_choice_is_read_in_later_phases_and_hotfixes(self):
        for name in ("08-review.md", "02-review.md"):
            for phase in ("verification", "code-review", "release"):
                self.assertEqual(set(self.left_out(f"- Load: {SKIP}", phase=phase, name=name,
                                                   current=["OTHER"])), {"load"}, (name, phase))

    def test_without_e2e_the_full_suite_is_left_out_too(self):
        self.assertEqual(set(self.left_out(f"- E2E: {SKIP}")), {"e2e", "e2e-full"})
        self.assertEqual(set(self.left_out(f"- E2E full: {SKIP}")), {"e2e-full"})
        self.assertEqual(self.kinds(f"- E2E full: {SKIP}\n- Load: {SKIP}"), {"e2e"})

    def test_free_evidence_names_belong_to_their_type(self):
        runs = [{"kind": "load-api", "exit_code": 0}, {"kind": "load-search", "exit_code": 0}]
        self.assertEqual(self.kinds("- E2E: N/A — no screen.", evidence=runs), {"load-search"})
        self.assertEqual(self.kinds(f"- E2E: {SKIP}\n- Load: {SKIP}", evidence=runs), set())
        failed = [*runs, {"kind": "load-api", "exit_code": 1}]
        self.assertEqual(self.left_out(f"- Load: {SKIP}", evidence=failed), {})

    def test_a_failed_run_cannot_be_left_out_afterwards(self):
        failed = [{"kind": "load", "exit_code": 0}, {"kind": "load", "exit_code": 1}]
        self.assertEqual(self.left_out(f"- Load: {SKIP}", evidence=failed), {})
        self.assertIn("load", self.kinds(f"- Load: {SKIP}", evidence=failed))
        passed = [*failed, {"kind": "load", "exit_code": 0}]
        self.assertEqual(set(self.left_out(f"- Load: {SKIP}", evidence=passed)), {"load"})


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

    def test_a_type_without_result_or_choice_asks_for_the_choice_not_for_a_run(self):
        self.fixture.accept()
        result = self.validate()
        missing = [c["message"] for c in result["checks"] if c["code"] == "missing-test-choice"]
        self.assertEqual([m.split(":")[0] for m in missing], ["e2e", "load"])
        self.assertTrue(all("NOT_RUN" in m and "only if the user chose it" in m for m in missing), missing)
        self.assertNotEqual(result["outcome"], "PASS")

    def test_a_failed_run_is_not_a_result(self):
        self.fixture.accept()
        self.fixture.state["evidence"] = [
            {"kind": "e2e", "command": "npx playwright test", "exit_code": 1}]
        codes = {(c["code"], c["message"]) for c in self.validate()["checks"]}
        self.assertIn(("failed-evidence", "e2e"), codes)


class LeftOutResultTests(scope_fixture.ScopeProject):
    """A load case the user did not choose: visible everywhere, blocking nowhere."""

    def setUp(self):
        super().setUp()
        self.files["pay:review"] = "docs/features/pay/08-review.md"
        self.review(f"- E2E: N/A — no screen.\n- Load: {SKIP}")

    def review(self, lines, kind="load", exit_code=None):
        self.write("docs/features/pay/08-review.md",
                   scope_fixture.document("pay:review", ["pay:plan"])
                   + f"\n## Test execution\n{lines}\n")
        self.state = self.accepted("pay")
        contracts = self.root / ".sdlc-kit/contracts/artifacts.json"
        known = json.loads(contracts.read_text())
        known["contracts"]["review"] = known["contracts"]["brief"]
        contracts.write_text(json.dumps(known))
        next(a for a in self.state["artifacts"] if a["id"] == "pay:review")["contract"] = "review"
        self.state["required_evidence"].append("load")
        self.state["requirements"].append(
            {"id": "NFR-001", "acceptance_criteria": ["p95 below 300 ms."], "tests": ["TC-002"],
             "tasks": ["TASK-001"], "sources": ["src/app.py"], "results": ["R-002"]})
        self.state["test_cases"].append({"id": "TC-002", "path": "tests/test_app.py", "result_id": "R-002"})
        self.state["results"].append({"id": "R-002", "status": "NOT_RUN", "kind": kind})
        if exit_code is not None:
            self.state["evidence"].append({**self.state["evidence"][0], "kind": "load",
                                           "exit_code": exit_code})
        self.save()

    def checks(self):
        return {(c["code"], c["outcome"]) for c in self.validate()["checks"]}

    def test_it_does_not_block_and_is_not_reported_as_a_pass(self):
        result = self.validate()
        self.assertEqual(result["outcome"], "PASS", result)
        self.assertIn(("not-run-by-choice", "NOT_RUN"), self.checks())
        self.assertIn(("not-measured", "NOT_RUN"), self.checks())
        measured = [c["message"] for c in result["checks"] if c["code"] == "not-measured"]
        self.assertEqual(measured, ["NFR-001"])

    def test_a_left_out_case_needs_no_script(self):
        self.state["test_cases"][1]["path"] = "e2e/never-written.spec.ts"
        self.save()
        self.assertEqual(self.validate()["outcome"], "PASS", self.problems())
        self.state["test_cases"][0]["path"] = "tests/never-written.py"
        self.save()
        self.assertIn("missing-test-file", self.problems())

    def test_a_requirement_with_another_passing_test_counts_as_measured(self):
        self.state["requirements"][1]["results"] = ["R-001", "R-002"]
        self.save()
        self.assertNotIn(("not-measured", "NOT_RUN"), self.checks())
        self.assertIn(("not-run-by-choice", "NOT_RUN"), self.checks())

    def test_a_pass_from_older_code_is_not_reported_as_current(self):
        """An earlier load run is neither demanded again nor shown as a pass."""
        old = {**self.state["evidence"][0], "kind": "load-api", "source_hashes": {}, "artifact_hashes": {}}
        self.state["evidence"].append(old)
        self.state["required_evidence"] = ["tests", "load-api"]
        self.state["results"][1] = {"id": "R-002", "status": "PASS", "evidence": 1}
        self.save()
        result = self.validate()
        self.assertEqual(result["outcome"], "PASS", self.problems())
        self.assertIn(("not-run-by-choice", "NOT_RUN"), self.checks())
        self.assertIn(("not-measured", "NOT_RUN"), self.checks())

    def test_without_the_users_choice_it_fails(self):
        self.review("Load was not needed.")
        self.assertIn(("unexplained-not-run", "FAIL"), self.checks())

    def test_other_tests_cannot_be_left_out(self):
        for kind in ("tests", "e2e", None):
            self.review(f"- Load: {SKIP}", kind=kind)
            self.assertIn(("unexplained-not-run", "FAIL"), self.checks(), kind)

    def test_a_failed_run_stays_a_failure(self):
        self.review(f"- Load: {SKIP}", exit_code=1)
        self.assertIn(("failed-evidence", "FAIL"), self.checks())
        self.assertIn(("unexplained-not-run", "FAIL"), self.checks())

    def test_closing_is_possible_and_names_what_was_not_measured(self):
        code, preview = self.scope("close", "pay")
        self.assertEqual((code, preview["status"]), (3, "READY"), preview)
        self.assertTrue(any("NFR-001" in item for item in preview["not_run"]), preview)
        code, closed = self.scope("close", "pay", "--response-ref", "ok")
        self.assertEqual((code, closed["status"]), (0, "CLOSED"), closed)
        record = json.loads((self.root / ".sdlc/closed/pay.json").read_text())
        self.assertEqual(record["not_run"], preview["not_run"])
        self.assertIn(("closed-not-run", "NOT_RUN"), self.checks())


class BuildGateTests(scope_fixture.ScopeProject):
    """The build owes the tests of the changed code and a compile, never the whole suite."""

    def setUp(self):
        super().setUp()
        self.state["phase"] = "implementation"
        self.state["approvals"][-1]["phase"] = "implementation"
        self.state["required_evidence"] = ["tests", "coverage", "load-api", "e2e"]
        self.state["evidence"][0].update(source_hashes={}, artifact_hashes={})
        self.run_checks("unit", "build")

    def run_checks(self, *kinds, exit_code=0):
        self.state["evidence"] = self.state["evidence"][:1]
        self.add_checks(*kinds, exit_code=exit_code)

    def add_checks(self, *kinds, exit_code=0):
        sources = {p: scope_fixture.sha(self.root / p) for p in ("src/app.py", "tests/test_app.py")}
        self.state["evidence"] += [
            {"kind": kind, "command": f"run {kind}", "exit_code": exit_code,
             "output_path": ".sdlc/evidence/pay/tests.log", "artifact_hashes": self.hashes(),
             "source_hashes": sources} for kind in kinds]
        self.save()

    def test_an_old_full_run_is_not_demanded_while_building(self):
        self.assertEqual(self.validate()["outcome"], "PASS", self.problems())
        self.run_checks("integration-pay", "typecheck")
        self.assertEqual(self.validate()["outcome"], "PASS", self.problems())

    def test_a_failed_full_run_waits_for_sdlc_test(self):
        self.state["results"][0]["status"] = "FAIL"
        self.state["evidence"][0]["exit_code"] = 1
        self.save()
        self.assertEqual(self.validate()["outcome"], "PASS", self.problems())

    def test_the_same_evidence_does_not_pass_sdlc_test(self):
        self.state["phase"] = "verification"
        self.state["approvals"][-1]["phase"] = "verification"
        self.save()
        for code in ("missing-evidence", "stale-evidence"):
            self.assertIn(code, self.problems())

    def test_tests_of_the_changed_code_and_a_compile_are_both_owed(self):
        for kinds in ((), ("unit",), ("build",)):
            self.run_checks(*kinds)
            self.assertIn("missing-build-check", self.problems(), kinds)

    def test_a_check_the_slice_declares_is_owed(self):
        self.state["required_evidence"].append("integration")
        self.run_checks("unit", "build")
        self.assertEqual(self.problems(), ["missing-evidence"])
        self.add_checks("integration")
        self.assertEqual(self.problems(), [])

    def test_failed_or_outdated_checks_block(self):
        self.run_checks("integration", exit_code=1)
        self.add_checks("unit", "build")
        self.assertIn("failed-evidence", self.problems())
        self.add_checks("integration")
        self.assertEqual(self.problems(), [])
        self.write("src/app.py", "def pay():\n    return 2\n")
        self.assertIn("stale-evidence", self.problems())

    def test_a_failed_result_of_a_build_check_blocks(self):
        self.state["results"][0].update(status="FAIL", evidence=1)
        self.save()
        self.assertIn("failed-test-result", self.problems())


if __name__ == "__main__":
    unittest.main()
