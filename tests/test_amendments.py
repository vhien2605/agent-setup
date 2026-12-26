"""One decision per shared-document change instead of re-approving every phase of every scope."""

import json
import unittest

from scope_fixture import ScopeProject, document

ANSWER = ("--response-ref", "question 2026-12-26: rule change", "--summary", "Adds an unrelated naming rule")


class AmendmentTests(ScopeProject):
    def setUp(self):
        super().setUp()
        base = json.loads(json.dumps(self.state))
        base.update(scope="app", workflow="sdlc-setup", phase="constraints", evidence=[], results=[],
                    required_evidence=[], requirements=[], test_cases=[], tasks=[],
                    artifacts=[base["artifacts"][0]], phase_artifacts=["base:constraints"],
                    approvals=[base["approvals"][0]])
        self.base = base
        self.accept_rules()

    def accept_rules(self, stamp="2026-12-01T00:00:00Z"):
        hashes = self.hashes()
        self.base["approvals"].append(self.approval("constraints", "base:constraints", [], stamp))
        self.base["semantic_review"] = {"status": "PASS", "notes": "Reviewed.", "artifact_hashes": {
            "base:constraints": hashes["base:constraints"]}}
        self.save(self.base)

    def change(self, text, stamp, accept=True):
        self.write("CONSTRAINTS.md", document("base:constraints", text=text))
        if accept:
            self.accept_rules(stamp)

    def test_without_a_decision_every_dependent_is_stale_as_before(self):
        self.change("Second.", "2026-12-02T00:00:00Z")
        self.assertEqual(self.problems(), ["stale-approval", "stale-dependency", "stale-evidence",
                                           "stale-semantic-review", "unaccepted-dependency"])

    def test_one_decision_keeps_unaffected_scopes_valid(self):
        self.change("Second.", "2026-12-02T00:00:00Z")
        code, report = self.scope("amend", "CONSTRAINTS.md", "--affects", "none", *ANSWER)
        self.assertEqual((code, report["status"]), (0, "AMENDED"), report)
        self.assertEqual(self.problems(), [])
        self.assertEqual(self.problems("app"), [])
        self.assertEqual(len(list((self.root / ".sdlc/amendments").glob("*.json"))), 1)

    def test_an_affected_scope_stays_stale(self):
        self.change("Second.", "2026-12-02T00:00:00Z")
        code, report = self.scope("amend", "CONSTRAINTS.md", "--affects", "pay", *ANSWER)
        self.assertEqual((code, report["status"]), (0, "AMENDED"), report)
        self.assertIn("stale-dependency", self.problems())

    def test_a_later_unrelated_change_cannot_hide_a_relevant_one(self):
        self.change("Relevant.", "2026-12-02T00:00:00Z")
        self.scope("amend", "CONSTRAINTS.md", "--affects", "pay", *ANSWER)
        self.change("Unrelated.", "2026-12-03T00:00:00Z")
        code, report = self.scope("amend", "CONSTRAINTS.md", "--affects", "none", *ANSWER)
        self.assertEqual((code, report["status"]), (0, "AMENDED"), report)
        self.assertIn("stale-dependency", self.problems())

    def test_an_undeclared_change_in_between_is_not_skipped(self):
        self.change("Undeclared.", "2026-12-02T00:00:00Z")
        self.change("Unrelated.", "2026-12-03T00:00:00Z")
        code, report = self.scope("amend", "CONSTRAINTS.md", "--affects", "none", *ANSWER)
        self.assertEqual((code, report["status"]), (0, "AMENDED"), report)
        self.assertEqual(report["covers"], [])
        self.assertIn("stale-dependency", self.problems())

    def test_chained_unrelated_changes_stay_valid(self):
        for number in (2, 3, 4):
            self.change(f"Version {number}.", f"2026-12-0{number}T00:00:00Z")
            self.scope("amend", "CONSTRAINTS.md", "--affects", "none", *ANSWER)
        self.assertEqual(self.problems(), [])

    def test_the_new_version_must_be_accepted_first(self):
        self.change("Second.", "2026-12-02T00:00:00Z", accept=False)
        code, report = self.scope("amend", "CONSTRAINTS.md", "--affects", "none", *ANSWER)
        self.assertEqual((code, report["status"]), (5, "REFUSED"), report)
        self.assertIn("stale-dependency", self.problems())

    def test_editing_again_after_the_decision_is_stale(self):
        self.change("Second.", "2026-12-02T00:00:00Z")
        self.scope("amend", "CONSTRAINTS.md", "--affects", "none", *ANSWER)
        self.write("CONSTRAINTS.md", document("base:constraints", text="Sneaky."))
        self.assertIn("stale-dependency", self.problems())

    def test_a_feature_document_cannot_be_amended_this_way(self):
        code, report = self.scope("amend", "docs/features/pay/plan.md", "--affects", "none", *ANSWER)
        self.assertEqual((code, report["status"]), (5, "REFUSED"), report)

    def test_preview_names_the_scopes_and_writes_nothing(self):
        self.change("Second.", "2026-12-02T00:00:00Z")
        code, report = self.scope("amend", "CONSTRAINTS.md")
        self.assertEqual((code, report["status"]), (3, "PREVIEW"), report)
        self.assertEqual(report["covers"], ["pay"])
        self.assertFalse((self.root / ".sdlc/amendments").exists())

    def test_unknown_affected_scope_is_an_error(self):
        self.change("Second.", "2026-12-02T00:00:00Z")
        code, report = self.scope("amend", "CONSTRAINTS.md", "--affects", "pya", *ANSWER)
        self.assertEqual((code, report["status"]), (4, "ERROR"), report)

    def test_closing_accepts_versions_a_decision_kept_valid(self):
        self.change("Second.", "2026-12-02T00:00:00Z")
        self.scope("amend", "CONSTRAINTS.md", "--affects", "none", *ANSWER)
        hashes = self.hashes()
        self.state["semantic_review"]["artifact_hashes"] = hashes
        self.state["evidence"][0]["artifact_hashes"] = hashes
        self.save()
        self.assertEqual(self.problems(), [])
        code, report = self.scope("close", "pay")
        self.assertEqual((code, report["status"], report["gaps"]), (3, "READY", []), report)

    def test_an_explicit_older_version_can_be_judged_once(self):
        first = self.hashes()["base:constraints"]
        self.change("Undeclared.", "2026-12-02T00:00:00Z")
        self.change("Third.", "2026-12-03T00:00:00Z")
        code, report = self.scope("amend", "CONSTRAINTS.md", "--from", first, "--affects", "none", *ANSWER)
        self.assertEqual((code, report["covers"]), (0, ["pay"]), report)
        self.assertEqual(self.problems(), [])
        code, report = self.scope("amend", "CONSTRAINTS.md", "--from", "0" * 64)
        self.assertEqual((code, report["status"]), (4, "ERROR"), report)

    def test_a_malformed_amendment_is_not_trusted(self):
        self.change("Second.", "2026-12-02T00:00:00Z")
        self.scope("amend", "CONSTRAINTS.md", "--affects", "none", *ANSWER)
        record = next((self.root / ".sdlc/amendments").glob("*.json"))
        value = json.loads(record.read_text())
        value["response_ref"] = ""
        record.write_text(json.dumps(value))
        self.assertIn("invalid-input", self.problems())


if __name__ == "__main__":
    unittest.main()
