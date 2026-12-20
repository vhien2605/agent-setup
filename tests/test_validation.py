"""Public validator seams approved in docs/framework-design/validation-plan.md."""

import importlib.util
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import shutil


MODULE_PATH = Path(__file__).parents[1] / ".sdlc-kit/scripts/validate.py"


def validator():
    spec = importlib.util.spec_from_file_location("sdlc_validate", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ArtifactContractTests(unittest.TestCase):
    def test_recorded_custom_home_conflict_and_symlink_are_rejected(self):
        folder = self.root / "custom/features/example"
        folder.mkdir(parents=True)
        legacy = folder / "03-adr.md"
        alternate = folder / "03-design.md"
        legacy.write_text(self.path.read_text())
        contracts_path = self.root / ".sdlc-kit/contracts/artifacts.json"
        contracts = json.loads(contracts_path.read_text())
        contracts["contracts"]["feature-architecture"] = contracts["contracts"]["brief"]
        contracts_path.write_text(json.dumps(contracts))
        self.state["artifacts"][0].update(
            path="custom/features/example/03-adr.md", contract="feature-architecture")
        self.accept()
        before = legacy.read_bytes(), json.dumps(self.state["approvals"])
        self.assertEqual(self.validate()["outcome"], "PASS")
        alternate.write_text("other home\n")
        with self.subTest("both regular"):
            self.assert_code("conflicting-design-homes", "FAIL")
            self.assertEqual(alternate.read_text(), "other home\n")
        alternate.unlink()
        alternate.symlink_to(legacy.name)
        with self.subTest("unsafe alternate"):
            self.assert_code("unsafe-design-home", "FAIL")
            self.assertTrue(alternate.is_symlink())
        self.assertEqual((legacy.read_bytes(), json.dumps(self.state["approvals"])), before)

    def test_legacy_home_is_accepted_and_symlinked_alternative_is_rejected(self):
        folder = self.root / "docs/features/example"
        folder.mkdir(parents=True)
        legacy = folder / "03-adr.md"
        legacy.write_text(self.path.read_text())
        contracts_path = self.root / ".sdlc-kit/contracts/artifacts.json"
        contracts = json.loads(contracts_path.read_text())
        contracts["contracts"]["feature-architecture"] = contracts["contracts"]["brief"]
        contracts_path.write_text(json.dumps(contracts))
        self.state["artifacts"][0].update(
            path="docs/features/example/03-adr.md", contract="feature-architecture")
        self.state["semantic_review"]["artifact_hashes"] = self.hashes()
        self.accept()
        before = legacy.read_bytes(), json.dumps(self.state["approvals"])
        self.assertEqual(self.validate()["outcome"], "PASS")
        (folder / "03-design.md").symlink_to(legacy.name)
        self.assert_code("unsafe-design-home", "FAIL")
        self.assertEqual((legacy.read_bytes(), json.dumps(self.state["approvals"])), before)

    def test_document_placeholder_controls_remain_for_json_yaml_and_markdown(self):
        module = validator()
        artifact = {"id": "DOC-001", "path": "brief.md", "contract": "doc",
                    "status": "IN_REVIEW", "dependencies": [], "traceability": []}
        for fmt, body in (("json", '{"value":"TODO"}'), ("yaml", "value: TODO\n")):
            with self.subTest(fmt=fmt):
                self.path.write_text(body)
                with self.assertRaises(ValueError):
                    module.validate_artifact(self.root, artifact, {"doc": {"format": fmt}}, [])
        self.path.write_text(
            "---\nid: DOC-001\nstatus: IN_REVIEW\ndependencies: []\ntraceability: []\n"
            "---\n## Problem\nTODO\n")
        checks = []
        module.validate_artifact(self.root, artifact, {"doc": {}}, checks)
        self.assertTrue(any(c["code"] == "placeholder-content" and c["outcome"] == "FAIL"
                            for c in checks), checks)

    def test_new_design_home_rejects_wrong_document_contract(self):
        folder = self.root / "docs/features/example"
        folder.mkdir(parents=True)
        (folder / "03-design.md").write_text(self.path.read_text())
        self.state["artifacts"][0]["path"] = "docs/features/example/03-design.md"
        self.assert_code("wrong-document-contract", "FAIL")

    def test_new_design_home_owns_adr_references(self):
        folder = self.root / "docs/features/example"
        folder.mkdir(parents=True)
        (folder / "03-design.md").write_text("# Design\n### ADR-001 — decision\n")
        (folder / "05-srs.md").write_text("# Requirements\nUses ADR-999.\n")
        state = {"artifacts": [
            {"path": "docs/features/example/03-design.md"},
            {"path": "docs/features/example/05-srs.md"},
        ]}
        checks = []
        validator().validate_cross_references(self.root, state, checks)
        self.assertTrue(any(c["code"] == "dangling-identifier" and "ADR-999" in c["message"]
                            for c in checks), checks)

    def test_feature_aggregate_conflict_is_rejected_without_mutation(self):
        folder = self.root / "docs/features/example"
        folder.mkdir(parents=True)
        old = folder / "03-adr.md"
        new = folder / "03-design.md"
        old.write_text(self.path.read_text())
        new.write_text(self.path.read_text())
        before = (old.read_bytes(), new.read_bytes())
        self.state["artifacts"][0]["path"] = "docs/features/example/03-adr.md"
        result = self.validate()
        self.assertTrue(any(c["code"] == "conflicting-design-homes"
                            for c in result["checks"]), result)
        self.assertEqual(result["outcome"], "FAIL")
        self.assertEqual((old.read_bytes(), new.read_bytes()), before)

    def test_source_file_contract_accepts_validator_literal_and_rejects_empty(self):
        module = validator()
        contracts = {"file": {"format": "text"}}
        artifact = {"id": "SOURCE-001", "path": "validator.py", "contract": "file"}
        path = self.root / artifact["path"]
        path.write_bytes(MODULE_PATH.read_bytes())
        checks = []
        self.assertIsNotNone(module.validate_artifact(self.root, artifact, contracts, checks))
        self.assertFalse(any(c["outcome"] == "FAIL" for c in checks), checks)
        path.write_text("")
        with self.assertRaises(ValueError):
            module.validate_artifact(self.root, artifact, contracts, [])

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        contracts = self.root / ".sdlc-kit/contracts"
        contracts.mkdir(parents=True)
        (contracts / "artifacts.json").write_text(json.dumps({
            "schema_version": 1,
            "contracts": {"brief": {"required_sections": ["Problem", "Acceptance criteria"],
                                    "required_metadata": ["id", "status", "dependencies",
                                                          "traceability"],
                                    "requires_acceptance_criteria": True}}
        }))
        self.path = self.root / "brief.md"
        self.path.write_text(
            "---\nid: DOC-001\nstatus: IN_REVIEW\ndependencies: []\ntraceability: []\n---\n"
            "# Change brief\n## Problem\nA real user need.\n"
            "## Acceptance criteria\n- A user can complete the agreed action.\n"
        )
        self.state = {
            "schema_version": 1, "scope": "example", "workflow": "feature",
            "phase": "discovery", "profile": "lightweight",
            "artifacts": [{"id": "DOC-001", "path": "brief.md", "contract": "brief",
                           "status": "IN_REVIEW", "dependencies": [], "traceability": []}],
            "approvals": [], "required_evidence": [], "evidence": [],
            "requirements": [], "test_cases": [], "tasks": [], "results": [],
            "semantic_review": {"status": "PASS", "artifact_hashes": self.hashes(),
                                "notes": "Problem and criteria reviewed."},
        }

    def hashes(self):
        return {"DOC-001": hashlib.sha256(self.path.read_bytes()).hexdigest()}

    def accept(self, fingerprints=None, dependencies=None):
        self.state["approvals"].append({
            "decision": "Accept", "artifacts": fingerprints or self.hashes(),
            "dependencies": dependencies or {},
            "phase": self.state["phase"],
            "timestamp": "2026-12-12T00:00:00Z", "source": "question",
            "response_ref": "synthetic test fixture, never a human approval",
        })

    def validate(self):
        return validator().validate_project(self.root, self.state)

    def assert_code(self, code, outcome=None):
        result = self.validate()
        self.assertTrue(any(c["code"] == code for c in result["checks"]), result)
        if outcome:
            self.assertEqual(result["outcome"], outcome, result)

    def test_code_files_are_evidence_bound_not_human_approved(self):
        contracts_path = self.root / ".sdlc-kit/contracts/artifacts.json"
        contracts = json.loads(contracts_path.read_text())
        contracts["contracts"]["file"] = {"format": "text", "required_sections": [],
                                          "required_metadata": [], "requires_acceptance_criteria": False}
        contracts_path.write_text(json.dumps(contracts))
        code = self.root / "src.py"
        code.write_text("print('ok')\n")
        self.state["artifacts"].append({"id": "FILE-001", "path": "src.py", "contract": "file",
                                        "status": "IN_REVIEW", "dependencies": ["DOC-001"],
                                        "traceability": []})
        self.state["source_files"] = ["src.py"]
        self.state["required_evidence"] = ["tests"]

        def hashes():
            return {"DOC-001": hashlib.sha256(self.path.read_bytes()).hexdigest(),
                    "FILE-001": hashlib.sha256(code.read_bytes()).hexdigest()}

        def record():
            (self.root / "tests.log").write_text("ok\n")
            self.state["semantic_review"]["artifact_hashes"] = hashes()
            self.state["evidence"] = [{"kind": "tests", "command": "python3 -m unittest", "exit_code": 0,
                                       "output_path": "tests.log", "artifact_hashes": hashes(),
                                       "source_hashes": {"src.py": hashlib.sha256(code.read_bytes()).hexdigest()}}]

        record()
        self.accept(fingerprints={"DOC-001": hashes()["DOC-001"]})
        result = self.validate()
        self.assertEqual(result["outcome"], "PASS", result)
        self.assertFalse(any(c["code"] in {"missing-approval", "unaccepted-dependency"}
                             for c in result["checks"]), result)
        code.write_text("print('changed')\n")
        self.assert_code("stale-evidence", "BLOCKED")
        record()
        self.assertEqual(self.validate()["outcome"], "PASS")

    def test_missing_artifact_fails_structure(self):
        self.state["artifacts"][0]["path"] = "missing.md"
        self.assert_code("missing-artifact", "FAIL")

    def test_missing_required_section_and_placeholder_fail(self):
        self.path.write_text(
            "---\nid: DOC-001\nstatus: DRAFT\ndependencies: []\ntraceability: []\n---\n"
            "## Problem\nTODO\n"
        )
        self.assert_code("missing-section", "FAIL")

    def test_complete_draft_without_approval_is_blocked(self):
        self.assert_code("missing-approval", "BLOCKED")

    def test_only_explicit_fresh_acceptance_passes(self):
        self.state["approvals"] = [{
            "decision": "Reject", "artifacts": self.hashes(), "dependencies": {},
            "phase": "discovery",
            "timestamp": "2026-12-12T00:00:00Z", "source": "question",
            "response_ref": "synthetic test fixture",
        }]
        self.assert_code("not-accepted", "BLOCKED")
        self.state["approvals"][0]["decision"] = "Accept"
        self.assertEqual(self.validate()["outcome"], "PASS")
        self.path.write_text(self.path.read_text() + "\nAn edited scope.\n")
        self.assert_code("stale-approval", "BLOCKED")

    def test_resume_rejects_malformed_empty_or_ambiguous_state(self):
        for value in ({}, {"schema_version": 99}, [],
                      {**self.state, "artifacts": []},
                      {**self.state, "artifacts": self.state["artifacts"] * 2}):
            with self.subTest(value=value):
                result = validator().validate_project(self.root, value)
                self.assertEqual(result["outcome"], "FAIL", result)

    def test_dependency_changes_invalidate_downstream_even_after_upstream_reacceptance(self):
        self.accept()
        downstream = self.root / "design.md"
        downstream.write_text(self.path.read_text().replace("DOC-001", "DOC-002").replace(
            "dependencies: []", "dependencies: [DOC-001]"))
        self.state["artifacts"].append({
            "id": "DOC-002", "path": "design.md", "contract": "brief",
            "status": "IN_REVIEW", "dependencies": ["DOC-001"], "traceability": [],
        })
        design_hash = {"DOC-002": hashlib.sha256(downstream.read_bytes()).hexdigest()}
        self.accept(design_hash, self.hashes())
        self.state["semantic_review"]["artifact_hashes"].update(design_hash)
        self.assertEqual(self.validate()["outcome"], "PASS")
        self.path.write_text(self.path.read_text() + "\nChanged requirement.\n")
        self.accept()
        self.state["semantic_review"]["artifact_hashes"].update(self.hashes())
        self.assert_code("stale-dependency", "BLOCKED")

    def test_acceptance_cannot_override_failed_semantic_review_or_missing_tests(self):
        self.accept()
        self.state["semantic_review"]["status"] = "FAIL"
        self.assert_code("semantic-review", "FAIL")
        self.state["semantic_review"]["status"] = "PASS"
        self.state["required_evidence"] = ["tests"]
        self.assert_code("missing-evidence", "BLOCKED")
        log = self.root / "test.log"
        log.write_text("one test passed\n")
        self.state["evidence"] = [{
            "kind": "tests", "command": "python3 -m unittest", "exit_code": 0,
            "output_path": "test.log", "artifact_hashes": self.hashes(),
        }]
        self.assertEqual(self.validate()["outcome"], "PASS")
        self.state["evidence"][0]["exit_code"] = 1
        self.assert_code("failed-evidence", "FAIL")

    def test_requirement_needs_criteria_and_traceable_test_task_code_result(self):
        self.accept()
        self.state["requirements"] = [{
            "id": "FR-001", "acceptance_criteria": [], "tests": [], "tasks": [],
            "sources": [], "results": [],
        }]
        self.assert_code("missing-criteria", "FAIL")
        source = self.root / "example.py"
        source.write_text("def behavior(): return True\n")
        test = self.root / "test_example.py"
        test.write_text("from example import behavior\nassert behavior() is True\n")
        log = self.root / "test.log"
        log.write_text("passed\n")
        self.state.update(
            phase="verification",
            requirements=[{"id": "FR-001", "acceptance_criteria": ["Returns true"],
                           "tests": ["TC-001"], "tasks": ["TASK-001"],
                           "sources": ["example.py"], "results": ["RESULT-001"]}],
            tasks=[{"id": "TASK-001"}],
            test_cases=[{"id": "TC-001", "path": "test_example.py", "result_id": "RESULT-001"}],
            results=[{"id": "RESULT-001", "status": "PASS", "evidence": 0}],
            required_evidence=["tests"],
            evidence=[{"kind": "tests", "command": "python3 test_example.py", "exit_code": 0,
                       "output_path": "test.log", "artifact_hashes": self.hashes(),
                       "source_hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                         for p in (source, test)}}],
        )
        self.accept()
        self.assertEqual(self.validate()["outcome"], "PASS")
        self.state["requirements"][0]["tests"] = ["TC-404"]
        self.assert_code("broken-traceability", "FAIL")

    def test_evidence_becomes_stale_when_declared_source_or_test_changes(self):
        self.accept()
        source = self.root / "source.py"
        source.write_text("answer = 42\n")
        log = self.root / "test.log"
        log.write_text("passed\n")
        self.state["requirements"] = [{
            "id": "FR-001", "acceptance_criteria": ["Answer is 42"], "tests": [],
            "tasks": [], "sources": ["source.py"], "results": [],
        }]
        self.state["required_evidence"] = ["tests"]
        self.state["evidence"] = [{
            "kind": "tests", "command": "python3 -m unittest", "exit_code": 0,
            "output_path": "test.log", "artifact_hashes": self.hashes(),
            "source_hashes": {"source.py": hashlib.sha256(source.read_bytes()).hexdigest()},
        }]
        self.assertEqual(self.validate()["outcome"], "PASS")
        source.write_text("answer = 43\n")
        self.assert_code("stale-source-evidence", "BLOCKED")

    def test_paths_cannot_escape_and_malformed_yaml_never_crashes(self):
        for value in ("../outside.md", "/etc/passwd"):
            with self.subTest(value=value):
                self.state["artifacts"][0]["path"] = value
                self.assert_code("invalid-input", "FAIL")
        self.state["artifacts"][0]["path"] = "brief.md"
        self.path.write_text("---\nid: [broken\n---\n## Problem\nA description\n")
        self.assert_code("invalid-input", "FAIL")

    def test_duplicate_yaml_keys_and_circular_dependencies_are_rejected(self):
        original = self.path.read_text()
        self.path.write_text(original.replace("id: DOC-001", "id: DOC-404\nid: DOC-001"))
        self.assert_code("invalid-input", "FAIL")
        self.path.write_text(original.replace("dependencies: []", "dependencies: [DOC-001]"))
        self.state["artifacts"][0]["dependencies"] = ["DOC-001"]
        self.assert_code("invalid-input", "FAIL")

    def test_empty_acceptance_section_cannot_borrow_following_section_content(self):
        self.path.write_text(
            self.path.read_text().replace("- A user can complete the agreed action.",
                                          "## Notes\nThis is not an acceptance criterion.")
        )
        self.assert_code("missing-criteria", "FAIL")

    def test_artifact_local_reference_must_exist_inside_project(self):
        self.path.write_text(self.path.read_text() + "\nSee [baseline](missing.md).\n")
        self.assert_code("broken-artifact-link", "FAIL")

    def test_symlink_escape_is_rejected_and_metadata_commands_are_never_executed(self):
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "outside.md"
            target.write_text(self.path.read_text())
            link = self.root / "escape.md"
            link.symlink_to(target)
            self.state["artifacts"][0]["path"] = "escape.md"
            self.assert_code("invalid-input", "FAIL")
        self.state["artifacts"][0]["path"] = "brief.md"
        self.state["required_evidence"] = ["tests"]
        self.state["evidence"] = [{
            "kind": "tests", "command": f"touch {self.root / 'not-authorized'}",
            "exit_code": 0, "output_path": "absent.log", "artifact_hashes": self.hashes(),
        }]
        self.assert_code("missing-evidence-output", "BLOCKED")
        self.assertFalse((self.root / "not-authorized").exists())

    def test_conditional_api_artifact_can_be_validated_without_markdown_frontmatter(self):
        contracts_path = self.root / ".sdlc-kit/contracts/artifacts.json"
        contracts = json.loads(contracts_path.read_text())
        contracts["contracts"]["api"] = {
            "format": "yaml", "required_keys": ["openapi", "info", "paths"],
        }
        contracts_path.write_text(json.dumps(contracts))
        self.path.write_text("openapi: 3.1.0\ninfo: {title: Example, version: 1.0.0}\npaths: {}\n")
        self.state["artifacts"][0]["contract"] = "api"
        self.state["semantic_review"]["artifact_hashes"] = self.hashes()
        self.accept()
        self.assertEqual(self.validate()["outcome"], "PASS")
        self.path.write_text("openapi: 3.1.0\ninfo: {}\n")
        self.assert_code("missing-structured-key", "FAIL")

    def test_result_evidence_is_checked_even_if_not_in_required_kind_list(self):
        self.accept()
        self.state["results"] = [{"id": "RESULT-001", "status": "PASS", "evidence": 0}]
        self.state["evidence"] = [{
            "kind": "tests", "command": "python3 -m unittest", "exit_code": 0,
            "output_path": "missing.log", "artifact_hashes": self.hashes(),
        }]
        self.assert_code("missing-evidence-output", "BLOCKED")

    def test_revise_pause_and_newer_rejection_revoke_prior_acceptance(self):
        self.accept()
        self.assertEqual(self.validate()["outcome"], "PASS")
        for decision in ("Revise", "Pause", "Reject"):
            with self.subTest(decision=decision):
                self.state["approvals"].append({
                    **self.state["approvals"][0], "decision": decision,
                })
                self.assert_code("not-accepted", "BLOCKED")
                self.accept()
                self.assertEqual(self.validate()["outcome"], "PASS")

    def test_unknown_resume_phase_or_workflow_cannot_skip_quality_checks(self):
        self.accept()
        for key in ("phase", "workflow"):
            with self.subTest(key=key):
                previous = self.state[key]
                self.state[key] = "invented-phase-to-skip-tests"
                self.assert_code("invalid-input", "FAIL")
                self.state[key] = previous

    def test_requirement_criteria_must_be_a_list_not_an_arbitrary_string(self):
        self.accept()
        self.state["requirements"] = [{
            "id": "FR-001", "acceptance_criteria": "x", "tests": [], "tasks": [],
            "sources": [], "results": [],
        }]
        self.assert_code("invalid-input", "FAIL")

    def test_prior_phase_acceptance_cannot_complete_a_new_phase_on_unchanged_bytes(self):
        self.accept()
        self.state["phase"] = "requirements"
        self.assert_code("missing-phase-approval", "BLOCKED")
        self.accept()
        self.assertEqual(self.validate()["outcome"], "PASS")

    def test_structured_artifact_cannot_have_two_ids_for_one_physical_file(self):
        contracts_path = self.root / ".sdlc-kit/contracts/artifacts.json"
        contracts_path.write_text(json.dumps({"contracts": {"plain": {"format": "text"}}}))
        self.path.write_text("A reviewed executable contract.\n")
        self.state["artifacts"][0]["contract"] = "plain"
        self.state["artifacts"].append({
            **self.state["artifacts"][0], "id": "DOC-002", "path": "./brief.md",
        })
        hashes = {key: self.hashes()["DOC-001"] for key in ("DOC-001", "DOC-002")}
        self.state["semantic_review"]["artifact_hashes"] = hashes
        self.accept(hashes)
        self.assert_code("invalid-input", "FAIL")


class FrameworkDiscoveryTests(unittest.TestCase):
    def test_governance_packaging_order_matches_output_map(self):
        root = MODULE_PATH.parents[2]
        mapping = json.loads((root / ".sdlc-kit/contracts/output-map.json").read_text())
        expected = [item["path"] for item in mapping["feature"]["markdown_files"]]
        text = (root / ".sdlc-kit/references/governance-state.md").read_text()
        packaging = text.split("## Canonical packaging", 1)[1].split("## Data contract", 1)[0]
        rows = [line.split("`")[1] for line in packaging.splitlines()
                if line[:1].isdigit() and "`" in line]
        self.assertEqual(rows, expected)
        self.assertIn("spec owns `01`–`02`", packaging)
        self.assertIn("plan owns `03`–`07`", packaging)

    def test_new_feature_default_design_home(self):
        root = MODULE_PATH.parents[2]
        mapping = json.loads((root / ".sdlc-kit/contracts/output-map.json").read_text())
        architecture = next(item for item in mapping["feature"]["markdown_files"]
                            if item["contract"] == "feature-architecture")
        self.assertEqual(architecture["path"], "03-design.md")

    def test_feature_outputs_follow_vsaf_architecture_then_srs_order(self):
        root = MODULE_PATH.parents[2]
        output_map = json.loads((root / ".sdlc-kit/contracts/output-map.json").read_text())
        self.assertEqual([doc["path"] for doc in output_map["feature"]["markdown_files"]], [
            "01-discovery.md", "02-prd.md", "03-design.md", "04-epics.md", "05-srs.md",
            "06-testcases.md", "07-impl-plan.md", "08-review.md", "09-ship.md",
        ])

    def test_architecture_precedes_requirements_in_every_feature_flow_like_vsaf(self):
        root = MODULE_PATH.parents[2]
        catalog = json.loads((root / ".sdlc-kit/workflows/catalog.json").read_text())
        rows = [row for key in catalog.values() if isinstance(key, list)
                for row in key if isinstance(row, dict) and row.get("kind") == "scenario"
                and "requirements" in row.get("phases", []) and "product" in row["phases"]
                and "architecture" in row["phases"]]
        self.assertTrue(rows)
        for row in rows:
            phases = row["phases"]
            self.assertLess(phases.index("product"), phases.index("architecture"), row["id"])
            self.assertLess(phases.index("architecture"), phases.index("requirements"), row["id"])
        output_map = json.loads((root / ".sdlc-kit/contracts/output-map.json").read_text())
        epics = next(d for d in output_map["feature"]["markdown_files"]
                     if d["path"] == "04-epics.md")
        self.assertEqual(epics["phases"], ["architecture"])

    def test_framework_rejects_output_documents_out_of_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder in (".claude", ".opencode/commands", ".sdlc-kit"):
                shutil.copytree(MODULE_PATH.parents[2] / folder, root / folder)
            path = root / ".sdlc-kit/contracts/output-map.json"
            mapping = json.loads(path.read_text())
            mapping["feature"]["markdown_files"].reverse()
            path.write_text(json.dumps(mapping))
            result = validator().validate_framework(root)
            self.assertEqual(result["outcome"], "FAIL")
            self.assertTrue(any(c["code"] == "invalid-catalog" for c in result["checks"]))

    def test_real_pack_catalog_and_adapters_are_complete(self):
        result = validator().validate_framework(MODULE_PATH.parents[2])
        self.assertEqual(result["outcome"], "PASS", result)

    def test_missing_command_adapter_or_phase_resource_fails_framework_gate(self):
        for missing in (".opencode/commands/sdlc-setup.md",
                        ".sdlc-kit/workflows/phases/onboarding.md",
                        ".sdlc-kit/contracts/content-rules.json",
                        ".sdlc-kit/templates/feature-plan.md"):
            with self.subTest(missing=missing), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                for folder in (".claude", ".opencode/commands", ".sdlc-kit"):
                    shutil.copytree(MODULE_PATH.parents[2] / folder, root / folder)
                (root / missing).unlink()
                result = validator().validate_framework(root)
                self.assertEqual(result["outcome"], "FAIL", result)
                self.assertTrue(any(c["code"] == "invalid-catalog" for c in result["checks"]))

    def test_readme_documents_every_public_command_and_has_valid_table_columns(self):
        root = MODULE_PATH.parents[2]
        readme = (root / "README.md").read_text()
        catalog = json.loads((root / ".sdlc-kit/workflows/catalog.json").read_text())
        for command in catalog["commands"]:
            self.assertIn(f"`/{command['id']}`", readme)
        lines = readme.splitlines()
        for i, line in enumerate(lines[:-1]):
            if line.startswith("|") and lines[i + 1].startswith("|"):
                separator = lines[i + 1]
                if all(c in "|:- " for c in separator):
                    columns = line.count("|")
                    self.assertEqual(columns, separator.count("|"), f"Line {i + 1}")
                    for row in lines[i + 2:]:
                        if not row.startswith("|"):
                            break
                        self.assertEqual(columns, row.count("|"), f"Table at line {i + 1}")

    def test_portable_skills_reject_mismatched_names_and_broken_resource_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / ".claude/skills/sdlc-example"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: wrong-name\ndescription: Example skill for verification\n---\n"
                "Read [missing guide](references/missing.md).\n"
            )
            result = validator().validate_framework(root)
            self.assertEqual(result["outcome"], "FAIL")
            self.assertTrue(any(c["code"] == "invalid-skill-name" for c in result["checks"]))
            self.assertTrue(any(c["code"] == "broken-local-link" for c in result["checks"]))

    def test_framework_detects_changed_vendored_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            references = root / ".sdlc-kit/references"
            references.mkdir(parents=True)
            (references / "method.md").write_text("Locally modified engineering procedure\n")
            (references / "provenance.json").write_text(json.dumps({
                "schema_version": 1, "repositories": {},
                "assets": [{"local_path": ".sdlc-kit/references/method.md", "local_sha256": "0" * 64}],
                "wrapper_hashes": [],
            }))
            result = validator().validate_framework(root)
            self.assertTrue(any(c["code"] == "provenance-mismatch" for c in result["checks"]), result)


if __name__ == "__main__":
    unittest.main()
