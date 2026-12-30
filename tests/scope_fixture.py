"""A small accepted scope that depends on one shared document. Synthetic, never a human approval."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".sdlc-kit/scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(f"fixture_{name}", SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def document(identity, dependencies=(), text="Body."):
    deps = json.dumps(list(dependencies))
    return (f"---\nid: \"{identity}\"\nstatus: IN_REVIEW\ndependencies: {deps}\ntraceability: []\n---\n"
            f"# {identity}\n## Purpose\n{text}\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ScopeProject(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "app"
        contracts = self.root / ".sdlc-kit/contracts"
        contracts.mkdir(parents=True)
        markdown = {"required_sections": ["Purpose"], "requires_acceptance_criteria": False,
                    "required_metadata": ["id", "status", "dependencies", "traceability"]}
        (contracts / "artifacts.json").write_text(json.dumps({"schema_version": 1, "contracts": {
            "brief": markdown, "constraints": markdown,
            "file": {"format": "text", "required_sections": [], "required_metadata": [],
                     "requires_acceptance_criteria": False}}}))
        self.files = {"base:constraints": "CONSTRAINTS.md", "pay:plan": "docs/features/pay/plan.md",
                      "pay:review": "docs/features/pay/review.md", "file:app": "src/app.py"}
        self.write("CONSTRAINTS.md", document("base:constraints", text="Use Java 21."))
        self.write("docs/features/pay/plan.md", document("pay:plan", ["base:constraints"]))
        self.write("docs/features/pay/review.md", document("pay:review", ["pay:plan"]))
        self.write("src/app.py", "def pay():\n    return 1\n")
        self.write("tests/test_app.py", "def test_pay():\n    pass\n")
        self.write(".sdlc/evidence/pay/tests.log", "1 passed\n")
        self.state = self.accepted("pay")
        self.save()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def hashes(self):
        return {i: sha(self.root / p) for i, p in self.files.items()}

    def approval(self, phase, identity, dependencies, stamp="2026-12-01T00:00:00Z"):
        hashes = self.hashes()
        return {"phase": phase, "decision": "Accept", "artifacts": {identity: hashes[identity]},
                "dependencies": {d: hashes[d] for d in dependencies}, "timestamp": stamp,
                "source": "question", "response_ref": "synthetic test fixture, never a human approval"}

    def accepted(self, scope):
        hashes = self.hashes()
        deps = {"base:constraints": [], "pay:plan": ["base:constraints"], "pay:review": ["pay:plan"],
                "file:app": ["pay:plan"]}
        kinds = {"base:constraints": "constraints", "file:app": "file"}
        sources = {p: sha(self.root / p) for p in ("src/app.py", "tests/test_app.py")}
        return {
            "schema_version": 1, "scope": scope, "workflow": "sdlc-review", "phase": "code-review",
            "profile": "standard", "phase_artifacts": ["pay:review"],
            "artifacts": [{"id": i, "path": p, "contract": kinds.get(i, "brief"), "status": "IN_REVIEW",
                           "dependencies": deps[i], "traceability": []} for i, p in self.files.items()],
            "approvals": [self.approval("constraints", "base:constraints", []),
                          self.approval("planning", "pay:plan", ["base:constraints"]),
                          self.approval("code-review", "pay:review", ["pay:plan", "base:constraints"])],
            "semantic_review": {"status": "PASS", "artifact_hashes": hashes, "notes": "Reviewed."},
            "required_evidence": ["tests"],
            "evidence": [{"kind": "tests", "command": "pytest", "exit_code": 0,
                          "output_path": ".sdlc/evidence/pay/tests.log",
                          "artifact_hashes": hashes, "source_hashes": sources}],
            "requirements": [{"id": "FR-001", "acceptance_criteria": ["Paying works."], "tests": ["TC-001"],
                              "tasks": ["TASK-001"], "sources": ["src/app.py"], "results": ["R-001"]}],
            "test_cases": [{"id": "TC-001", "path": "tests/test_app.py", "result_id": "R-001"}],
            "tasks": [{"id": "TASK-001"}],
            "results": [{"id": "R-001", "status": "PASS", "evidence": 0}],
        }

    def save(self, state=None):
        state = state or self.state
        self.write(f".sdlc/state/{state['scope']}.json", json.dumps(state, indent=2))

    def validate(self, scope="pay"):
        state = json.loads((self.root / f".sdlc/state/{scope}.json").read_text())
        return load("validate").validate_project(self.root, state)

    def problems(self, scope="pay"):
        return sorted({c["code"] for c in self.validate(scope)["checks"] if c["outcome"] != "PASS"})

    def scope(self, *args):
        result = subprocess.run([sys.executable, str(SCRIPTS / "scope.py"), *args, "--project", str(self.root)],
                                text=True, capture_output=True)
        output = result.stdout if result.stdout.strip() else result.stderr
        self.assertNotIn("Traceback", result.stderr)
        return result.returncode, json.loads(output)
