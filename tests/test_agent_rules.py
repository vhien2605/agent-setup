"""Managed AGENTS.md / CLAUDE.md instruction blocks derived from accepted setup docs."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".sdlc-kit/scripts/agent_rules.py"

OVERVIEW = """# Overview

## Purpose
Shop API for small merchants.

## Stack
- Python 3.12, FastAPI

## Agent rules
- Never edit files under `migrations/` by hand.
"""
CONSTRAINTS = """# Engineering constraints

## Constraints and quality floor
| Constraint | Rationale/source | Measurable floor | Owner |
|---|---|---|---|
| Coverage | policy | >= 80% lines | tech lead |

## Commands and negative controls
| Trusted project command | Required scope | Actual control/evidence path | Failure behavior |
|---|---|---|---|
| `pytest -q` | all tests | evidence/pytest.log | nonzero blocks merge |

## Agent rules
- Run `pytest -q` before reporting a task done.
"""
GLOSSARY = """# Glossary

| Term | Definition |
|---|---|
| Merchant | A seller account that owns products |
"""


def run(root, *args):
    return subprocess.run([sys.executable, str(SCRIPT), *args, "--project", str(root)],
                          text=True, capture_output=True)


def make_project(directory):
    root = Path(directory)
    (root / "docs/project").mkdir(parents=True)
    (root / "docs/project/overview.md").write_text(OVERVIEW)
    (root / "docs/project/constraints.md").write_text(CONSTRAINTS)
    (root / "docs/project/glossary.md").write_text(GLOSSARY)
    return root


class SyncTests(unittest.TestCase):
    def test_sync_creates_both_files_with_detailed_content(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_project(d)
            result = run(root, "sync")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "UPDATED")
            agents = (root / "AGENTS.md").read_text()
            for expected in ("Shop API for small merchants", "Python 3.12", "pytest -q",
                             ">= 80% lines", "Merchant", "Never edit files under `migrations/`",
                             "Run `pytest -q` before reporting", "sdlc-governance",
                             "context.py read", "docs/project/constraints.md"):
                self.assertIn(expected, agents)
            self.assertNotIn(".sdlc-kit/bin/", agents)
            claude = (root / "CLAUDE.md").read_text()
            self.assertIn("@AGENTS.md", claude)

    def test_sync_is_idempotent(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_project(d)
            run(root, "sync")
            before = (root / "AGENTS.md").read_text(), (root / "CLAUDE.md").read_text()
            second = run(root, "sync")
            self.assertEqual(json.loads(second.stdout)["status"], "CURRENT")
            self.assertEqual(before, ((root / "AGENTS.md").read_text(), (root / "CLAUDE.md").read_text()))

    def test_user_text_outside_block_is_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_project(d)
            (root / "AGENTS.md").write_text("# My rules\n\nAlways answer in Vietnamese.\n")
            (root / "CLAUDE.md").write_text("Personal note.\n")
            self.assertEqual(run(root, "sync").returncode, 0)
            self.assertTrue((root / "AGENTS.md").read_text().startswith("# My rules\n\nAlways answer in Vietnamese.\n"))
            self.assertTrue((root / "CLAUDE.md").read_text().startswith("Personal note.\n"))
            (root / "docs/project/glossary.md").write_text(GLOSSARY + "| Order | A purchase |\n")
            self.assertEqual(run(root, "sync").returncode, 0)
            text = (root / "AGENTS.md").read_text()
            self.assertIn("Always answer in Vietnamese.", text)
            self.assertIn("| Order |", text)
            self.assertEqual(text.count("sdlc-kit:agent-rules:start"), 1)

    def test_new_rule_marks_stale_then_sync_updates(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_project(d)
            run(root, "sync")
            self.assertEqual(run(root, "check").returncode, 0)
            (root / "docs/project/overview.md").write_text(OVERVIEW + "- Prefer small commits.\n")
            stale = run(root, "check")
            self.assertEqual(stale.returncode, 3)
            self.assertEqual(json.loads(stale.stdout)["status"], "STALE")
            self.assertEqual(run(root, "sync").returncode, 0)
            self.assertIn("Prefer small commits.", (root / "AGENTS.md").read_text())
            self.assertEqual(run(root, "check").returncode, 0)

    def test_check_reports_missing_without_writing(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_project(d)
            result = run(root, "check")
            self.assertEqual(result.returncode, 3)
            self.assertEqual(json.loads(result.stdout)["status"], "MISSING")
            self.assertFalse((root / "AGENTS.md").exists())

    def test_hand_edited_block_is_not_overwritten_without_force(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_project(d)
            run(root, "sync")
            path = root / "AGENTS.md"
            path.write_text(path.read_text().replace("Merchant", "Merchant (hand edited)"))
            (root / "docs/project/overview.md").write_text(OVERVIEW + "- New rule.\n")
            blocked = run(root, "sync")
            self.assertEqual(blocked.returncode, 5)
            self.assertEqual(json.loads(blocked.stderr)["code"], "EDITED")
            self.assertIn("hand edited", path.read_text())
            self.assertEqual(run(root, "sync", "--force").returncode, 0)
            self.assertNotIn("hand edited", path.read_text())
            self.assertIn("New rule.", path.read_text())

    def test_malformed_markers_fail_without_writing(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_project(d)
            run(root, "sync")
            path = root / "AGENTS.md"
            path.write_text(path.read_text().replace("<!-- sdlc-kit:agent-rules:end -->", ""))
            before = path.read_text()
            result = run(root, "sync")
            self.assertEqual(result.returncode, 4)
            self.assertEqual(path.read_text(), before)

    def test_symlink_target_is_refused(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as outside:
            root = make_project(d)
            victim = Path(outside) / "victim.md"
            victim.write_text("keep")
            os.symlink(victim, root / "AGENTS.md")
            result = run(root, "sync")
            self.assertEqual(result.returncode, 4)
            self.assertEqual(victim.read_text(), "keep")

    def test_works_without_any_setup_docs_and_says_so(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            result = run(root, "sync")
            self.assertEqual(result.returncode, 0, result.stderr)
            text = (root / "AGENTS.md").read_text()
            self.assertIn("not yet established", text)
            self.assertIn("sdlc-governance", text)

    def test_alternate_canonical_homes_are_read(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "CONSTRAINTS.md").write_text(CONSTRAINTS)
            (root / "GLOSSARY.md").write_text(GLOSSARY)
            run(root, "sync")
            text = (root / "AGENTS.md").read_text()
            self.assertIn("pytest -q", text)
            self.assertIn("Merchant", text)

    def test_oversized_source_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_project(d)
            (root / "docs/project/overview.md").write_text("x" * 300000)
            result = run(root, "sync")
            self.assertEqual(result.returncode, 4)
            self.assertFalse((root / "AGENTS.md").exists())


class TableTests(unittest.TestCase):
    def generate(self, constraints):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "CONSTRAINTS.md").write_text(constraints)
            self.assertEqual(run(root, "sync").returncode, 0)
            return (root / "AGENTS.md").read_text()

    def tables(self, text):
        blocks, current = [], []
        for line in text.splitlines() + [""]:
            if line.startswith("|"):
                current.append(line)
            elif current:
                blocks.append(current)
                current = []
        return blocks

    def test_tables_keep_their_separator_row(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_project(d)
            run(root, "sync")
            blocks = self.tables((root / "AGENTS.md").read_text())
        self.assertEqual(len(blocks), 3)
        for block in blocks:
            self.assertRegex(block[1], r"^\|(\s*:?-{3,}:?\s*\|)+$")

    def test_separate_tables_in_one_section_stay_separate(self):
        text = self.generate("## Constraints and quality floor\n| A | B |\n|---|---|\n| 1 | 2 |\n\n"
                             "| C | D |\n|---|---|\n| 3 | 4 |\n")
        self.assertEqual([len(b) for b in self.tables(text)], [3, 3])

    def test_long_constraint_tables_keep_every_row(self):
        rows = "".join(f"| rule-{n} | {'reason ' * 12} | floor-{n} | owner |\n" for n in range(30))
        text = self.generate("## Constraints and quality floor\n| C | R | F | O |\n|---|---|---|---|\n" + rows)
        for n in range(30):
            self.assertIn(f"floor-{n}", text)

    def test_comparison_operators_are_not_placeholders(self):
        text = self.generate("## Constraints and quality floor\n| C | F |\n|---|---|\n"
                             "| latency | p95 < 200ms and coverage >= 80% |\n| <platform> | <threshold> |\n")
        self.assertIn("p95 < 200ms", text)
        self.assertNotIn("<platform>", text)


class WiringTests(unittest.TestCase):
    def test_setup_workflow_has_final_agent_instructions_step(self):
        setup = (ROOT / ".sdlc-kit/workflows/commands/setup.md").read_text()
        self.assertIn("agent_rules.py sync", setup)
        self.assertIn("AGENTS.md", setup)
        self.assertIn("CLAUDE.md", setup)

    def test_auto_update_rule_is_in_shared_protocol(self):
        text = (ROOT / ".sdlc-kit/workflows/README.md").read_text()
        self.assertIn("agent_rules.py check", text)
        self.assertIn("agent_rules.py sync", text)

    def test_cli_exposes_agent_rules(self):
        result = subprocess.run(["node", str(ROOT / ".sdlc-kit/bin/sdlc-kit.mjs"), "--help"],
                                text=True, capture_output=True)
        self.assertIn("agent-rules", result.stdout)

    def test_package_ships_script(self):
        package = json.loads((ROOT / "package.json").read_text())
        self.assertIn(".sdlc-kit/scripts/agent_rules.py", package["files"])




class HookNoticeTests(unittest.TestCase):
    HOOK = ROOT / ".sdlc-kit/scripts/context_hook.py"

    def start(self, root):
        result = subprocess.run([sys.executable, str(self.HOOK)], text=True, capture_output=True,
                                input=json.dumps({"hook_event_name": "SessionStart", "cwd": str(root)}),
                                env={**os.environ, "CLAUDE_PROJECT_DIR": str(root)})
        self.assertEqual(result.returncode, 0)
        return json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]

    def test_session_start_flags_outdated_agent_instructions_without_writing(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_project(d)
            (root / ".sdlc/state").mkdir(parents=True)
            (root / ".sdlc/state/demo.json").write_text('{"schema_version": 1, "scope": "demo"}')
            self.assertNotIn("agent_rules.py sync", self.start(root))
            run(root, "sync")
            self.assertNotIn("agent_rules.py sync", self.start(root))
            (root / "docs/project/overview.md").write_text(OVERVIEW + "- Another rule.\n")
            before = (root / "AGENTS.md").read_text()
            self.assertIn("agent_rules.py sync", self.start(root))
            self.assertEqual((root / "AGENTS.md").read_text(), before)


if __name__ == "__main__":
    unittest.main()
