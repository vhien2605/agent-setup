"""Every user story carries a plain description and a Mermaid logic flow."""

import json
import unittest

import test_validation as support

ROOT = support.MODULE_PATH.parents[2]
FLOW = """```mermaid
flowchart TD
    A(["Shopper opens cart"]) --> B["Submit payment"]
    B --> C{"Payment accepted?"}
    C -- "Yes" --> D(["Order confirmed"])
    C -- "No" --> E(["Error shown, cart kept"])
```"""


class StoryDiagramTests(unittest.TestCase):
    def setUp(self):
        self.fixture = support.ArtifactContractTests("runTest")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        path = self.fixture.root / ".sdlc-kit/contracts/artifacts.json"
        document = json.loads(path.read_text())
        document["contracts"]["brief"]["content_rules"] = {"records": [{
            "section": "Problem", "prefix": "US", "fields": ["Description"],
            "diagram": "mermaid-flowchart"}]}
        path.write_text(json.dumps(document))
        module = support.validator()
        self.fixture.state["semantic_review"]["contract_hashes"] = {
            "DOC-001": module.contract_fingerprint(module.load_contracts(self.fixture.root)["brief"])}

    def write(self, records):
        self.fixture.path.write_text(self.fixture.path.read_text().replace("A real user need.", records))
        self.fixture.state["semantic_review"]["artifact_hashes"] = self.fixture.hashes()
        self.fixture.accept()

    def story(self, diagram, number=1):
        return f"### US-00{number} — Pay\n- Description: Shopper pays for the cart.\n\n{diagram}\n"

    def test_story_with_flowchart_passes(self):
        self.write(self.story(FLOW))
        result = self.fixture.validate()
        self.assertEqual(result["outcome"], "PASS", result)

    def assert_missing(self, records):
        self.write(records)
        self.fixture.assert_code("missing-story-diagram", "FAIL")

    def test_story_without_diagram_fails(self):
        self.assert_missing(self.story(""))

    def test_unfilled_template_diagram_fails(self):
        self.assert_missing(self.story(FLOW.replace("Submit payment", "<main step>")))

    def test_line_breaks_in_labels_are_allowed(self):
        self.write(self.story(FLOW.replace("Submit payment", "Submit<br/>payment")))
        self.assertEqual(self.fixture.validate()["outcome"], "PASS")

    def test_diagram_without_a_decision_branch_fails(self):
        self.assert_missing(self.story("```mermaid\nflowchart TD\n  A --> B\n  B --> C\n```"))

    def test_other_diagram_types_fail(self):
        self.assert_missing(self.story("```mermaid\nsequenceDiagram\n  A->>B: {x} --> y --> z\n```"))

    def test_one_story_cannot_borrow_anothers_diagram(self):
        self.assert_missing(self.story(FLOW) + "\n" + self.story("", number=2))

    def test_diagram_inside_an_outer_example_fence_does_not_count(self):
        self.assert_missing(self.story("````md\n" + FLOW + "\n````"))


class StoryTemplateTests(unittest.TestCase):
    def test_product_profile_requires_description_and_flowchart(self):
        profiles = json.loads((ROOT / ".sdlc-kit/contracts/content-rules.json").read_text())["profiles"]
        record = next(r for r in profiles["product"]["records"] if r["prefix"] == "US")
        self.assertIn("Description", record["fields"])
        self.assertEqual(record.get("diagram"), "mermaid-flowchart")

    def test_templates_and_phase_guide_show_the_flowchart(self):
        for name in ("templates/feature-product.md", "templates/product.md"):
            text = (ROOT / ".sdlc-kit" / name).read_text()
            self.assertIn("- Description:", text, name)
            self.assertIn("```mermaid\nflowchart TD", text, name)
        self.assertIn("mermaid", (ROOT / ".sdlc-kit/workflows/phases/product.md").read_text().lower())


if __name__ == "__main__":
    unittest.main()
