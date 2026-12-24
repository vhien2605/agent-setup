"""At the design checkpoint, cross-component flows carry a Mermaid sequence diagram."""

import json
import unittest

import test_validation as support

ROOT = support.MODULE_PATH.parents[2]
SEQUENCE = """```mermaid
sequenceDiagram
    participant API as Order API
    participant Pay as Payment
    API->>Pay: POST /charges
    alt accepted
        Pay-->>API: 201 charge
    else declined
        Pay-->>API: 402 declined
    end
```"""


class SequenceDiagramTests(unittest.TestCase):
    def setUp(self):
        self.fixture = support.ArtifactContractTests("runTest")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        path = self.fixture.root / ".sdlc-kit/contracts/artifacts.json"
        document = json.loads(path.read_text())
        document["contracts"]["brief"]["content_rules"] = {
            "diagrams": [{"section": "Problem", "type": "mermaid-sequence"}]}
        path.write_text(json.dumps(document))
        module = support.validator()
        self.fixture.state["semantic_review"]["contract_hashes"] = {
            "DOC-001": module.contract_fingerprint(module.load_contracts(self.fixture.root)["brief"])}

    def write(self, problem, extra=""):
        text = self.fixture.path.read_text().replace("A real user need.", problem)
        self.fixture.path.write_text(text + extra)
        self.fixture.state["semantic_review"]["artifact_hashes"] = self.fixture.hashes()
        self.fixture.accept()

    def assert_passes(self, problem, extra=""):
        self.write(problem, extra)
        result = self.fixture.validate()
        self.assertEqual(result["outcome"], "PASS", result)

    def assert_missing(self, problem, extra=""):
        self.write(problem, extra)
        self.fixture.assert_code("missing-sequence-diagram", "FAIL")

    def test_sequence_diagram_with_error_branch_passes(self):
        self.assert_passes(SEQUENCE)

    def test_no_diagram_fails(self):
        self.write("Order calls payment.")
        self.fixture.state["approvals"] = []
        self.fixture.assert_code("missing-sequence-diagram", "FAIL")

    def test_diagram_without_an_error_branch_fails(self):
        self.write("```mermaid\nsequenceDiagram\n  A->>B: go\n  B-->>A: ok\n```")
        self.fixture.state["approvals"] = []
        self.fixture.assert_code("invalid-sequence-diagram", "FAIL")


class SequenceRuleTests(unittest.TestCase):
    def setUp(self):
        self.module = support.validator()

    def test_accepts_alt_and_opt(self):
        body = SEQUENCE.split("\n", 1)[1].rsplit("\n", 1)[0]
        self.assertTrue(self.module.is_sequence_flow("mermaid", body))
        self.assertTrue(self.module.is_sequence_flow(
            "mermaid", "sequenceDiagram\n A->>B: go\n opt cache miss\n  B->>C: load\n end"))

    def test_accepts_hyphenated_service_names(self):
        self.assertTrue(self.module.is_sequence_flow(
            "mermaid", "sequenceDiagram\n api-gateway->>user-service: GET /me\n"
                       " alt ok\n  user-service-->>api-gateway: 200\n else\n"
                       "  user-service--xapi-gateway: 503\n end"))

    def test_notes_are_not_messages(self):
        self.assertFalse(self.module.is_sequence_flow(
            "mermaid", "sequenceDiagram\n A->>B: go\n Note over A,B: a -> b: c\n opt x\n end"))

    def test_generic_types_in_messages_are_not_placeholders(self):
        for label in ("200 List<Message>", "Result<List<Item>>", "Map<String, User>", "GET /users/<id>"):
            body = f"sequenceDiagram\n A->>B: go\n opt x\n  B-->>A: {label}\n end"
            self.assertTrue(self.module.is_sequence_flow("mermaid", body), label)

    def test_accepts_frontmatter_title_and_semicolon(self):
        rest = "\n A->>B: go\n opt x\n  B-->>A: ok\n end"
        for head in ("---\ntitle: Send message\n---\nsequenceDiagram", "sequenceDiagram;"):
            self.assertTrue(self.module.is_sequence_flow("mermaid", head + rest), head)

    def test_rejected_diagram_says_why(self):
        rules = {"diagrams": [{"section": "Data", "type": "mermaid-sequence"}]}
        for body, reason in (
                ("A->>B: <operation>\n opt x\n B-->>A: ok\n end", "placeholder <operation>"),
                ("A->>B: go\n B-->>A: ok", "no alt/opt/break/critical"),
                ("A->>B: go\n opt x\n end", "fewer than two messages")):
            checks = []
            self.module.validate_content(
                f"## Data\n```mermaid\nsequenceDiagram\n {body}\n```\n",
                {"content_rules": rules}, None, "DOC", checks)
            self.assertEqual([c["code"] for c in checks], ["invalid-sequence-diagram"], body)
            self.assertIn(reason, checks[0]["message"])

    def test_rejects_incomplete_diagrams(self):
        for body in (
                "flowchart TD\n A --> B",
                "sequenceDiagram\n A->>A: a\n opt x\n  A->>A: b\n end",
                "sequenceDiagram\n A->>B: only one\n opt x\n end",
                "sequenceDiagram\n A->>B: <call>\n opt x\n  B-->>A: ok\n end"):
            self.assertFalse(self.module.is_sequence_flow("mermaid", body), body)

    def test_not_applicable_needs_a_reason(self):
        rules = {"diagrams": [{"section": "Data", "type": "mermaid-sequence"}]}
        for applicability, missing in (
                ("- Sequence diagram: N/A — the scope is one component.", False),
                ("- Sequence diagram: N/A", True),
                ("- Sequence diagram: N/A — <reason>", True),
                ("Nothing to add.", True)):
            checks = []
            self.module.validate_content(
                f"## Data\nOne component.\n## Applicability\n{applicability}\n",
                {"content_rules": rules}, None, "DOC", checks)
            self.assertEqual(any(c["code"] == "missing-sequence-diagram" for c in checks),
                             missing, applicability)

    def test_real_contract_requires_it_only_at_design(self):
        contract = self.module.load_contracts(ROOT)["feature-architecture"]
        self.assertEqual(self.module.content_rules(contract, "design")["diagrams"],
                         [{"section": "Data and interactions", "type": "mermaid-sequence"}])
        for phase in ("architecture", "interfaces", "implementation", None):
            self.assertEqual(self.module.content_rules(contract, phase)["diagrams"], [], phase)

    def test_template_teaches_the_rule(self):
        text = (ROOT / ".sdlc-kit/templates/feature-architecture.md").read_text()
        self.assertIn("```mermaid\nsequenceDiagram", text)
        self.assertIn("Sequence diagram: N/A", text)


class AcceptedDesignTests(unittest.TestCase):
    """A design already accepted byte-for-byte is not judged again by the new rule."""

    def test_accept_of_current_bytes_exempts_the_diagram_rule(self):
        case = SequenceDiagramTests("test_no_diagram_fails")
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.write("Order calls payment.")
        result = case.fixture.validate()
        self.assertEqual(result["outcome"], "PASS", result)

    def test_accept_also_exempts_a_rejected_diagram(self):
        case = SequenceDiagramTests("test_no_diagram_fails")
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.write("```mermaid\nsequenceDiagram\n  A->>B: go\n```")
        result = case.fixture.validate()
        self.assertEqual(result["outcome"], "PASS", result)


if __name__ == "__main__":
    unittest.main()
