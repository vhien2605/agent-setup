"""A closed scope is judged by its accepted snapshot, not by code written later."""

import json
import subprocess
import unittest

from scope_fixture import ROOT, ScopeProject, document, load, sha

ANSWER = ("--response-ref", "question 2026-12-26: close pay")


class CloseTests(ScopeProject):
    def drift(self):
        """What later scopes do: move code, edit the shared rules."""
        (self.root / "src/app.py").unlink()
        self.write("tests/test_app.py", "changed later\n")
        self.write("CONSTRAINTS.md", document("base:constraints", text="Use Java 25."))

    def test_fixture_is_accepted_and_later_work_turns_it_red(self):
        self.assertEqual(self.validate()["outcome"], "PASS")
        self.drift()
        self.assertIn("missing-artifact", self.problems())

    def test_closed_scope_survives_later_code_and_rule_changes(self):
        code, report = self.scope("close", "pay", *ANSWER)
        self.assertEqual((code, report["status"]), (0, "CLOSED"), report)
        self.drift()
        result = self.validate()
        self.assertEqual(result["outcome"], "PASS", result)
        self.assertEqual([c["code"] for c in result["checks"]], ["closed-scope"])

    def test_scope_can_be_closed_after_the_drift_already_happened(self):
        self.drift()
        code, report = self.scope("close", "pay", *ANSWER)
        self.assertEqual((code, report["status"]), (0, "CLOSED"), report)
        self.assertEqual(report["gaps"], [])
        self.assertEqual(report["changed_since_acceptance"], 2)
        self.assertEqual(self.validate()["outcome"], "PASS")

    def test_preview_writes_nothing_and_an_answer_is_required(self):
        code, report = self.scope("close", "pay")
        self.assertEqual((code, report["status"]), (3, "READY"), report)
        self.assertFalse((self.root / ".sdlc/closed").exists())

    def test_own_document_changed_after_closing_is_reported(self):
        self.scope("close", "pay", *ANSWER)
        self.write("docs/features/pay/plan.md", document("pay:plan", ["base:constraints"], "Rewritten."))
        self.assertEqual(self.problems(), ["closed-document-changed"])

    def test_state_changed_after_closing_is_reported(self):
        self.scope("close", "pay", *ANSWER)
        self.state["phase"] = "implementation"
        self.save()
        self.assertEqual(self.problems(), ["closure-outdated"])

    def test_reopening_restores_the_strict_check_and_keeps_history(self):
        self.scope("close", "pay", *ANSWER)
        self.drift()
        code, report = self.scope("reopen", "pay", "--response-ref", "question: reopen")
        self.assertEqual((code, report["status"]), (0, "OPEN"), report)
        self.assertIn("missing-artifact", self.problems())
        self.assertEqual(len(list((self.root / ".sdlc/closed/history").glob("pay-*.json"))), 1)
        code, report = self.scope("reopen", "pay", "--response-ref", "question: reopen")
        self.assertEqual((code, report["status"]), (4, "ERROR"))

    def test_other_scopes_stay_strict(self):
        other = json.loads(json.dumps(self.state))
        other["scope"] = "refund"
        self.save(other)
        self.scope("close", "pay", *ANSWER)
        self.drift()
        self.assertIn("missing-artifact", self.problems("refund"))


class RefusalTests(ScopeProject):
    def refused(self, *flags):
        self.save()
        code, report = self.scope("close", "pay", *ANSWER, *flags)
        self.assertEqual((code, report["status"]), (5, "REFUSED"), report)
        self.assertFalse((self.root / ".sdlc/closed").exists())
        return json.dumps(report["blocking"])

    def test_failed_or_missing_evidence_can_never_be_closed(self):
        self.state["evidence"][0]["exit_code"] = 1
        self.assertIn("failed-evidence", self.refused("--accept-gaps"))
        self.state["evidence"] = []
        self.state["results"] = []
        self.assertIn("missing-evidence", self.refused("--accept-gaps"))

    def test_rejected_or_unapproved_documents_can_never_be_closed(self):
        self.state["approvals"][-1]["decision"] = "Revise"
        self.assertIn("not-accepted", self.refused("--accept-gaps"))
        self.state["approvals"].pop()
        self.assertIn("missing-approval", self.refused("--accept-gaps"))

    def test_work_before_verification_cannot_be_closed(self):
        self.state["phase"] = "implementation"
        self.state["approvals"][-1]["phase"] = "implementation"
        self.assertIn("implementation", self.refused("--accept-gaps"))

    def test_a_project_level_scope_stays_open(self):
        self.state["scope"] = "app"
        self.save()
        code, report = self.scope("close", "app", *ANSWER)
        self.assertEqual((code, report["status"]), (5, "REFUSED"), report)
        self.assertIn("no-own-document", json.dumps(report["blocking"]))


class GapTests(ScopeProject):
    """Old scopes whose own documents were edited without a new acceptance."""

    def setUp(self):
        super().setUp()
        self.write("docs/features/pay/plan.md", document("pay:plan", ["base:constraints"], "Renamed."))

    def test_gaps_need_a_separate_yes_and_stay_visible(self):
        code, report = self.scope("close", "pay", *ANSWER)
        self.assertEqual((code, report["status"]), (5, "GAPS"), report)
        self.assertIn("docs/features/pay/plan.md", json.dumps(report["gaps"]))
        code, report = self.scope("close", "pay", *ANSWER, "--accept-gaps")
        self.assertEqual((code, report["status"]), (0, "CLOSED"), report)
        result = self.validate()
        self.assertEqual(result["outcome"], "PASS")
        codes = [c["code"] for c in result["checks"]]
        self.assertEqual(codes, ["closed-scope", "closed-with-gap"])

    def test_a_rebound_approval_that_the_evidence_never_saw_is_a_gap(self):
        self.write("CONSTRAINTS.md", document("base:constraints", text="Use Java 25."))
        self.state["approvals"].append(self.approval("constraints", "base:constraints", []))
        self.save()
        code, report = self.scope("close", "pay", *ANSWER)
        self.assertEqual((code, report["status"]), (5, "GAPS"), report)
        self.assertIn("stale-approval", json.dumps(report["gaps"]))


    def test_a_file_the_last_review_never_covered_is_a_gap(self):
        self.write("src/extra.py", "x = 1\n")
        self.state["artifacts"].append({"id": "file:extra", "path": "src/extra.py", "contract": "file",
                                        "status": "IN_REVIEW", "dependencies": [], "traceability": []})
        self.save()
        self.assertIn("never-reviewed: 1", json.dumps(self.scope("close", "pay")[1]["gaps"]))


class ListTests(ScopeProject):
    def test_list_shows_each_scope_and_changes_nothing(self):
        before = sha(self.root / ".sdlc/state/pay.json")
        code, report = self.scope("list")
        self.assertEqual(code, 0)
        self.assertEqual(report["scopes"], [
            {"scope": "pay", "phase": "code-review", "status": "OPEN", "outcome": "PASS",
             "closable": "READY"}])
        self.scope("close", "pay", *ANSWER)
        self.assertEqual(self.scope("list")[1]["scopes"][0]["status"], "CLOSED")
        self.assertEqual(sha(self.root / ".sdlc/state/pay.json"), before)

    def test_unsafe_scope_names_are_refused(self):
        for name in ("../pay", "Pay", ".sdlc"):
            code, report = self.scope("close", name, *ANSWER)
            self.assertEqual((code, report["status"]), (4, "ERROR"), name)

    def test_symlinked_closure_folder_is_refused(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        (self.root / ".sdlc/closed").symlink_to(outside, target_is_directory=True)
        code, report = self.scope("close", "pay", *ANSWER)
        self.assertEqual((code, report["status"]), (4, "ERROR"), report)
        self.assertEqual(list(outside.iterdir()), [])

    def test_a_closed_scope_does_not_trigger_session_hooks(self):
        self.scope("close", "pay", *ANSWER)
        self.assertIsNone(load("context_hook")._scope(self.root))


class WiringTests(unittest.TestCase):
    def test_commands_and_docs_know_about_closing(self):
        package = json.loads((ROOT / "package.json").read_text())
        self.assertIn(".sdlc-kit/scripts/scope.py", package["files"])
        help_text = subprocess.run(["node", str(ROOT / ".sdlc-kit/bin/sdlc-kit.mjs"), "--help"],
                                   text=True, capture_output=True).stdout
        self.assertIn("scope list|close|reopen|amend", help_text)
        for name in ("workflows/README.md", "workflows/phases/release.md", "contracts/runtime-state.md"):
            self.assertIn("scope.py close", (ROOT / ".sdlc-kit" / name).read_text(), name)


if __name__ == "__main__":
    unittest.main()
