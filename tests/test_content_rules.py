"""Content regressions: headings and a blanket PASS are not document completeness."""
import json
from pathlib import Path
import tempfile
import unittest

import test_validation as support


class ContentRuleTests(unittest.TestCase):
    def setUp(self):
        self.fixture = support.ArtifactContractTests("runTest")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def rules(self, value):
        path = self.fixture.root / ".sdlc-kit/contracts/artifacts.json"
        document = json.loads(path.read_text())
        document["contracts"]["brief"]["content_rules"] = value
        path.write_text(json.dumps(document))
        module = support.validator()
        self.fixture.state["semantic_review"]["contract_hashes"] = {
            "DOC-001": module.contract_fingerprint(
                module.load_contracts(self.fixture.root)["brief"]),
        }

    def assert_code(self, code, outcome="FAIL"):
        self.fixture.state["semantic_review"]["artifact_hashes"] = self.fixture.hashes()
        self.fixture.accept()
        self.fixture.assert_code(code, outcome)

    def test_heading_with_no_content_is_not_a_complete_section(self):
        self.rules({"sections": ["Problem"]})
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.", ""))
        self.assert_code("empty-required-section")

    def test_required_table_needs_real_rows_not_only_header(self):
        self.rules({"tables": [{"section": "Problem", "columns": ["ID", "Evidence"]}]})
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.", "| ID | Evidence |\n|---|---|"))
        self.assert_code("missing-content-table")

    def test_required_table_rejects_empty_or_placeholder_cells(self):
        self.rules({"tables": [{"section": "Problem", "columns": ["ID", "Evidence"]}]})
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.", "| ID | Evidence |\n|---|---|\n| FR-001 | <source> |"))
        self.assert_code("incomplete-content-table")

    def test_bare_na_is_not_a_justified_required_field(self):
        self.rules({"records": [{"section": "Problem", "prefix": "FR",
                                 "fields": ["Source"]}]})
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.", "### FR-001: Login\n- Source: N/A\n"))
        self.assert_code("incomplete-content-record")

    def test_requirement_record_needs_preconditions_errors_and_oracle(self):
        self.rules({"records": [{
            "section": "Problem", "prefix": "FR",
            "fields": ["Source", "Preconditions", "Error cases", "Acceptance criteria"],
        }]})
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.", "### FR-001: Login\n- Source: PR-001\n"))
        self.assert_code("incomplete-content-record")

    def test_fenced_example_does_not_count_as_a_real_requirement(self):
        self.rules({"records": [{"section": "Problem", "prefix": "FR",
                                 "fields": ["Source"]}]})
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.", "```md\n### FR-001: Login\n- Source: PR-001\n```"))
        self.assert_code("missing-content-record")

    def test_phase_only_rule_is_not_required_before_implementation(self):
        self.rules({"by_phase": {"implementation": {"sections": ["Actual execution"]}}})
        self.fixture.accept()
        self.assertEqual(self.fixture.validate()["outcome"], "PASS")
        self.fixture.state["phase"] = "implementation"
        self.assert_code("empty-required-section")

    def test_unknown_phase_cannot_silently_disable_content_checks(self):
        self.rules({"by_phase": {"implemntation": {"sections": ["Evidence"]}}})
        self.assert_code("invalid-input")

    def test_required_table_cannot_be_weakened_to_zero_rows(self):
        self.rules({"tables": [{"section": "Problem", "columns": ["ID"], "min_rows": 0}]})
        self.assert_code("invalid-input")

    def test_chapter_order_is_a_content_contract_not_a_word_count(self):
        self.rules({"chapters": ["0. Document control", "1. Introduction"]})
        self.fixture.path.write_text(self.fixture.path.read_text() +
                                     "\n## 1. Introduction\nIntro.\n"
                                     "## 0. Document control\nRevision.\n")
        self.assert_code("wrong-document-chapters")

    def test_blanket_semantic_pass_is_not_criterion_level_review(self):
        self.rules({"semantic_criteria": ["scope_evidence"]})
        self.assert_code("missing-semantic-criterion", "BLOCKED")

    def test_semantic_check_needs_rationale_and_real_section(self):
        self.rules({"semantic_criteria": ["scope_evidence"]})
        self.fixture.state["semantic_review"]["artifact_reviews"] = {
            "DOC-001": {"scope_evidence": {
                "status": "PASS", "rationale": "Reviewed.", "sections": ["Not a real section"],
            }},
        }
        self.assert_code("invalid-semantic-criterion", "BLOCKED")

    def test_failed_criterion_cannot_be_overridden_by_top_level_pass(self):
        self.rules({"semantic_criteria": ["scope_evidence"]})
        self.fixture.state["semantic_review"]["artifact_reviews"] = {
            "DOC-001": {"scope_evidence": {
                "status": "FAIL", "rationale": "Scope evidence contradicts the stated problem.",
                "sections": ["Problem"],
            }},
        }
        self.assert_code("unresolved-semantic-criterion")

    def test_generic_reviewed_note_is_not_a_semantic_rationale(self):
        self.rules({"semantic_criteria": ["scope_evidence"]})
        self.fixture.state["semantic_review"]["artifact_reviews"] = {
            "DOC-001": {"scope_evidence": {
                "status": "PASS", "rationale": "Reviewed.", "sections": ["Problem"],
            }},
        }
        self.assert_code("invalid-semantic-criterion", "BLOCKED")

    def test_changed_contract_invalidates_semantic_review_without_editing_document(self):
        self.rules({"semantic_criteria": ["scope_evidence"]})
        self.fixture.state["semantic_review"]["artifact_reviews"] = {
            "DOC-001": {"scope_evidence": {
                "status": "PASS", "rationale": "The observed access need is stated in Problem.",
                "sections": ["Problem"],
            }},
        }
        path = self.fixture.root / ".sdlc-kit/contracts/artifacts.json"
        document = json.loads(path.read_text())
        document["contracts"]["brief"]["content_rules"]["sections"] = ["Problem"]
        path.write_text(json.dumps(document))
        self.assert_code("stale-semantic-contract", "BLOCKED")

    def test_table_parser_preserves_escaped_and_inline_code_pipes(self):
        self.rules({"tables": [{"section": "Problem", "columns": ["ID", "Evidence"]}]})
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.",
            "| ID | Evidence |\n|---|---|\n| FR-001 | `a|b` and c\\|d are actual inputs. |"))
        self.fixture.state["semantic_review"]["artifact_hashes"] = self.fixture.hashes()
        self.fixture.accept()
        self.assertEqual(self.fixture.validate()["outcome"], "PASS")

    def test_record_ids_cannot_repeat_even_with_identical_headings(self):
        self.rules({"records": [{"section": "Problem", "prefix": "FR", "fields": ["Source"]}]})
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.", "### FR-001: Login\n- Source: BR-001\n"
            "### FR-001: Login\n- Source: BR-002\n"))
        self.assert_code("duplicate-content-record")

    def test_all_numbered_templates_expose_required_profile_sections(self):
        root = support.MODULE_PATH.parents[2]
        module = support.validator()
        contracts = module.load_contracts(root)
        mapping = json.loads((root / ".sdlc-kit/contracts/output-map.json").read_text())
        documents = mapping["feature"]["markdown_files"] + mapping["hotfix"]["markdown_files"]
        for document in documents:
            with self.subTest(document=document["path"]):
                headings = module.document_sections((root / document["template"]).read_text())
                contract = contracts[document["contract"]]
                for section in contract["required_sections"]:
                    self.assertIn(section.casefold(), headings)
                for rules in contract.get("content_rules", {}).get("by_phase", {}).values():
                    for section in rules.get("sections", []):
                        self.assertIn(section.casefold(), headings)

    def test_real_srs_profile_checks_each_fr_not_just_the_first(self):
        module = support.validator()
        contract = module.load_contracts(support.MODULE_PATH.parents[2])["feature-requirements"]
        rule = next(rule for rule in contract["content_rules"]["records"] if rule["prefix"] == "FR")
        self.rules({"records": [{**rule, "section": "Problem"}]})
        complete = "### FR-001: First behavior\n" + "\n".join(
            f"- {field}: Concrete requirement-specific fixture value."
            for field in rule["fields"])
        incomplete = "\n### FR-002: Second behavior\n- Source: PR-002\n"
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.", complete + incomplete))
        self.assert_code("incomplete-content-record")
        result = self.fixture.validate()
        self.assertTrue(any("fr-002" in c["message"] for c in result["checks"]
                            if c["code"] == "incomplete-content-record"))

    def test_production_content_floor_cannot_silently_shrink(self):
        root = support.MODULE_PATH.parents[2]
        profiles = json.loads((root / ".sdlc-kit/contracts/content-rules.json").read_text())[
            "profiles"]
        expected = {
            ("requirements", "FR"): {"Source", "Actor", "Preconditions", "Inputs", "Main flow",
                                     "Postconditions", "Error cases", "Acceptance criteria"},
            ("requirements", "NFR"): {"Source", "Attribute", "Environment", "Metric",
                                      "Threshold", "Assessment"},
            ("product", "US"): {"Source", "Actor", "Goal", "Acceptance criteria"},
            ("architecture", "ADR"): {"Status", "Context", "Drivers", "Options", "Decision",
                                       "Rationale", "Consequences", "Supersession"},
            ("epics", "EPIC"): {"Value", "Requirements", "Scope", "Owner", "Dependencies",
                                "Definition of done"},
            ("epics", "STORY"): {"Source", "Acceptance criteria", "Affected paths", "Owner",
                                 "Dependencies"},
            ("test-design", "TC"): {"Requirements", "Priority", "Type", "Preconditions", "Data",
                                    "Steps", "Expected result", "Oracle", "Automation"},
            ("planning", "TASK"): {"Outcome", "Requirements and tests", "Affected paths",
                                    "Dependencies", "Validation command", "Definition of done", "Status"},
        }
        for (profile, prefix), fields in expected.items():
            record = next(r for r in profiles[profile]["records"] if r["prefix"] == prefix)
            self.assertTrue(fields.issubset(record["fields"]), (profile, prefix))
        chapters = profiles["requirements"]["chapters"]
        self.assertEqual([int(chapter.split(".")[0]) for chapter in chapters], list(range(12)))

    def test_vsaf_phase_specific_content_cannot_silently_disappear(self):
        root = support.MODULE_PATH.parents[2]
        profiles = json.loads((root / ".sdlc-kit/contracts/content-rules.json").read_text())[
            "profiles"]

        def columns(profile, section):
            return next(t["columns"] for t in profiles[profile]["tables"]
                        if t["section"] == section)

        discovery = profiles["discovery"]
        for section in ("Domain research", "PRFAQ applicability", "Decision"):
            self.assertIn(section, discovery["sections"])
        self.assertEqual(columns("discovery", "Decision"),
                         ["Decision", "Rationale", "Reversal evidence", "Owner"])
        self.assertIn("decision_is_proceed_pivot_or_kill_with_reversal_evidence",
                      discovery["semantic_criteria"])
        self.assertIn("Blast radius", columns("product", "Impact assessment"))
        adr = next(r for r in profiles["architecture"]["records"] if r["prefix"] == "ADR")
        self.assertIn("Grill basis", adr["fields"])
        self.assertIn("Severity summary", profiles["review"]["sections"])
        self.assertIn("Quality gate", profiles["review"]["sections"])
        self.assertIn("Coverage map", profiles["test-design"]["sections"])
        self.assertEqual(columns("test-design", "Coverage map"),
                         ["Source path or seam", "TC", "Coverage gap"])

    def test_vague_modal_language_is_rejected_in_requirement_text(self):
        self.rules({"forbidden_terms": [{"section": "Problem",
                                         "terms": ["should", "might", "optionally"]}]})
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.", "The system should reject empty input."))
        self.assert_code("vague-requirement-language")

    def test_forbidden_terms_rule_cannot_be_malformed(self):
        self.rules({"forbidden_terms": [{"section": "Problem", "terms": []}]})
        module = support.validator()
        with self.assertRaises(ValueError):
            module.content_rules(module.load_contracts(self.fixture.root)["brief"], None)

    def test_remaining_vsaf_outputs_are_locked(self):
        root = support.MODULE_PATH.parents[2]
        profiles = json.loads((root / ".sdlc-kit/contracts/content-rules.json").read_text())[
            "profiles"]
        ec = next(r for r in profiles["requirements"]["records"] if r["prefix"] == "EC")
        self.assertEqual(ec["fields"], ["Condition", "Expected behavior", "Requirements"])
        self.assertEqual({r["section"] for r in profiles["requirements"]["forbidden_terms"]},
                         {"Functional requirements", "Quality requirements"})
        for section in ("Pull request", "Merge strategy"):
            self.assertIn(section, profiles["release"]["sections"])
        for section in ("Impact", "Scope and working tree"):
            self.assertIn(section, profiles["review"]["sections"])
        self.assertIn("Checkpoint review", profiles["planning"]["sections"])

    def test_multiline_field_value_counts_but_empty_label_does_not(self):
        self.rules({"records": [{"section": "Problem", "prefix": "FR",
                                 "fields": ["Error cases", "Source"]}]})
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.",
            "### FR-001: Login\n- Error cases:\n  - Wrong password: generic failure.\n- Source: PR-001\n"))
        self.assert_code("artifact-checked", "PASS")
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "  - Wrong password: generic failure.\n", ""))
        self.assert_code("incomplete-content-record")

    def test_label_qualifier_in_parentheses_is_accepted_but_empty_value_is_not(self):
        self.rules({"records": [{"section": "Problem", "prefix": "FR", "fields": ["Source"]}]})
        text = self.fixture.path.read_text()
        self.fixture.path.write_text(text.replace(
            "A real user need.", "### FR-001: Login\n- Source (planned): PR-001\n"))
        self.assert_code("artifact-checked", "PASS")
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "PR-001", ""))
        self.assert_code("incomplete-content-record")

    def test_cited_identifier_must_be_defined_in_its_owning_document(self):
        module = support.validator()
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "05-srs.md").write_text("### FR-001 — Login\n- Source: PR-001\n")
            (root / "06-testcases.md").write_text(
                "### TC-001 — Login\n- Requirements: FR-001, FR-009\n")
            state = {"artifacts": [{"path": "05-srs.md"}, {"path": "06-testcases.md"}]}
            checks = []
            module.validate_cross_references(root, state, checks)
            codes = [(c["code"], c["message"]) for c in checks]
            self.assertEqual(codes, [("dangling-identifier", "06-testcases.md: FR-009")])
            (root / "06-testcases.md").write_text(
                "### TC-001 — Login\n- Requirements: FR-001\n")
            checks.clear()
            module.validate_cross_references(root, state, checks)
            self.assertEqual(checks, [])

    def test_cross_document_name_consistency_is_a_required_semantic_criterion(self):
        root = support.MODULE_PATH.parents[2]
        profiles = json.loads((root / ".sdlc-kit/contracts/content-rules.json").read_text())[
            "profiles"]
        for name in ("architecture", "epics", "test-design", "planning"):
            self.assertIn("shared_names_routes_fields_and_codes_agree_across_documents",
                          profiles[name]["semantic_criteria"])

    def test_upstream_defect_and_proportionality_criteria_are_required(self):
        root = support.MODULE_PATH.parents[2]
        profiles = json.loads((root / ".sdlc-kit/contracts/content-rules.json").read_text())[
            "profiles"]
        for name in ("requirements", "epics", "test-design", "planning"):
            for criterion in ("upstream_defects_are_reopened_not_worked_around",
                              "records_are_proportionate_and_not_duplicated"):
                self.assertIn(criterion, profiles[name]["semantic_criteria"], name)
        epics = (root / ".sdlc-kit/templates/epics.md").read_text()
        self.assertIn("test files are named later by `06-testcases.md`", epics)
        quality = (root / ".sdlc-kit/contracts/content-quality.md").read_text()
        for heading in ("## Upstream defects", "## Proportionality"):
            self.assertIn(heading, quality)

    def test_srs_cannot_opt_out_by_declaring_itself_a_plain_file(self):
        path = self.fixture.root / ".sdlc-kit/contracts/artifacts.json"
        document = json.loads(path.read_text())
        document["contracts"]["file"] = {"format": "text"}
        path.write_text(json.dumps(document))
        renamed = self.fixture.root / "05-srs.md"
        self.fixture.path.rename(renamed)
        self.fixture.path = renamed
        self.fixture.state["artifacts"][0].update(path="05-srs.md", contract="file")
        self.assert_code("wrong-document-contract")

    def test_shared_framework_contracts_do_not_require_copying_kit_to_app(self):
        self.fixture.accept()
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory)
            (app / "brief.md").write_bytes(self.fixture.path.read_bytes())
            result = support.validator().validate_project(
                app, self.fixture.state, self.fixture.root)
            self.assertEqual(result["outcome"], "PASS", result)
            self.assertFalse((app / ".sdlc-kit").exists())

    def test_complete_srs_fixture_passes_real_structural_content_contract(self):
        module = support.validator()
        root = support.MODULE_PATH.parents[2]
        source = root / "tests/fixtures/login-srs-complete.md"
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory)
            (app / "05-srs.md").write_bytes(source.read_bytes())
            checks = []
            module.validate_artifact(app, {
                "id": "login-html-node:requirements", "path": "05-srs.md",
                "contract": "feature-requirements", "status": "IN_REVIEW",
                "dependencies": [], "traceability": [],
            }, module.load_contracts(root), checks, "requirements")
            self.assertEqual(module.report(checks)["outcome"], "PASS", checks)

    def test_valid_detailed_content_and_grounded_review_can_pass(self):
        self.rules({
            "sections": ["Problem"],
            "tables": [{"section": "Problem", "columns": ["ID", "Evidence"]}],
            "records": [{"section": "Problem", "prefix": "FR", "fields": ["Source"]}],
            "semantic_criteria": ["scope_evidence"],
        })
        self.fixture.path.write_text(self.fixture.path.read_text().replace(
            "A real user need.",
            "| ID | Evidence |\n|---|---|\n| BR-001 | User cannot access their account. |\n"
            "### FR-001: Login\n- Source: BR-001\n"))
        self.fixture.state["semantic_review"]["artifact_hashes"] = self.fixture.hashes()
        self.fixture.state["semantic_review"]["artifact_reviews"] = {
            "DOC-001": {"scope_evidence": {
                "status": "PASS",
                "rationale": "Problem links the observed access failure to BR-001 and FR-001.",
                "sections": ["Problem"],
            }},
        }
        self.fixture.accept()
        self.assertEqual(self.fixture.validate()["outcome"], "PASS")


if __name__ == "__main__":
    unittest.main()
