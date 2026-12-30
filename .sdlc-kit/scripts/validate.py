"""Read-only SDLC artifact checks. Not an execution or approval-writing engine."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
from typing import Any, Callable

try:
    import yaml
except ImportError:
    raise ImportError(f'PyYAML is missing; run: "{sys.executable}" -m pip install PyYAML') from None

Json = dict[str, Any]
STATUSES = {"DRAFT", "IN_REVIEW", "ACCEPTED", "REJECTED", "BLOCKED", "SUPERSEDED"}
PHASES = {
    "onboarding", "constraints", "discovery", "business", "product", "requirements",
    "domain", "architecture", "design", "interfaces", "test-design", "planning",
    "implementation", "verification", "code-review", "security", "performance",
    "investigation", "refactoring", "completion", "release", "retrospective",
}
COMMANDS = {
    "onboard", "constraints", "discover", "brd", "prd", "srs", "domain", "architect",
    "design", "api-design", "test-design", "tasks", "implement", "verify", "code-review",
    "security", "performance", "debug", "refactor", "complete", "release", "retro",
    "setup", "spec", "plan", "build", "test", "review", "ship", "greenfield", "feature",
    "module", "enhance", "hotfix", "migrate", "architecture-change", "incident",
}
OUTPUT_FILENAMES = {
    "feature": [
        "01-discovery.md", "02-prd.md", "03-design.md", "04-epics.md", "05-srs.md",
        "06-testcases.md", "07-impl-plan.md", "08-review.md", "09-ship.md",
    ],
    "hotfix": ["01-analysis.md", "02-review.md", "03-ship.md"],
}
DOCUMENT_CONTRACTS = {
    "01-discovery.md": {"discovery"},
    "02-prd.md": {"business", "product", "feature-product"},
    "03-adr.md": {"domain", "architecture", "feature-architecture"},
    "03-design.md": {"domain", "architecture", "feature-architecture"},
    "04-epics.md": {"epics"},
    "05-srs.md": {"requirements", "feature-requirements"},
    "06-testcases.md": {"test-design"},
    "07-impl-plan.md": {"planning", "implementation", "feature-plan"},
    "08-review.md": {"verification", "review", "feature-review"},
    "09-ship.md": {"completion", "release"},
    "01-analysis.md": {"investigation", "hotfix-analysis"},
    "02-review.md": {"verification", "review", "feature-review"},
    "03-ship.md": {"completion", "release"},
}
SCOPE_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SHA256 = re.compile(r"[0-9a-f]{64}")
# Project-level documents many scopes depend on; only these can be amended with one decision.
SHARED_CONTRACTS = {"context", "constraints", "domain"}
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME)\b|\{\{[^}]+\}\}|<insert[^>]*>", re.I)

# An unfilled `<...>` template slot; `List<Message>` and `/users/<id>` are content.
PLACEHOLDER_TAG = re.compile(r"(?<![\w/])<(?!br\s*/?>)[A-Za-z][^<>]*>")


def unique_yaml_keys(node: yaml.Node | None, seen: set[int] | None = None) -> None:
    visited = set() if seen is None else seen
    if node is None:
        return
    if id(node) in visited:
        raise ValueError("YAML aliases are not supported in artifact metadata")
    visited.add(id(node))
    if isinstance(node, yaml.MappingNode):
        keys: set[str] = set()
        for key, value in node.value:
            if not isinstance(key, yaml.ScalarNode) or key.tag != "tag:yaml.org,2002:str":
                raise ValueError("YAML metadata keys must be strings")
            if key.value in keys:
                raise ValueError(f"Duplicate YAML key: {key.value}")
            keys.add(key.value)
            unique_yaml_keys(value, visited)
    elif isinstance(node, yaml.SequenceNode):
        for child in node.value:
            unique_yaml_keys(child, visited)


def kit_version() -> str:
    """Version recorded by the installer, or the package version in the source checkout."""
    kit = Path(__file__).resolve().parents[1]
    for path in (kit / "installation.json", kit.parent / "package.json"):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if path.name == "installation.json" or record.get("name") == "@hienvm6/sdlc-kit":
            return str(record.get("version") or "unknown (installed before 0.7.0)")
    return "unknown"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def contained(root: Path, value: Any) -> Path:
    if not isinstance(value, str) or not value or Path(value).is_absolute():
        raise ValueError(f"Expected project-relative path: {value!r}")
    path = (root / value).resolve()
    if ".." in Path(value).parts or not path.is_relative_to(root.resolve()):
        raise ValueError(f"Path escapes project: {value}")
    return path


def check(checks: list[Json], category: str, code: str, message: str,
          outcome: str = "PASS") -> None:
    checks.append(dict(category=category, code=code, message=message, outcome=outcome))


def report(checks: list[Json]) -> Json:
    outcomes = {c["outcome"] for c in checks}
    outcome = "FAIL" if "FAIL" in outcomes else "BLOCKED" if "BLOCKED" in outcomes else "PASS"
    return dict(outcome=outcome, checks=checks)


def frontmatter(text: str) -> tuple[Json, str]:
    parts = text.split("---", 2)
    if len(parts) != 3 or parts[0].strip():
        raise ValueError("YAML frontmatter is required")
    unique_yaml_keys(yaml.compose(parts[1], Loader=yaml.SafeLoader))
    metadata = yaml.safe_load(parts[1])
    if not isinstance(metadata, dict):
        raise ValueError("Frontmatter must be a mapping")
    return metadata, parts[2]


def visible_markdown(body: str) -> str:
    lines: list[str] = []
    fence = ""
    for line in body.splitlines():
        marker = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if marker:
            token = marker.group(1)
            if not fence:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = ""
            continue
        if not fence:
            lines.append(line)
    return re.sub(r"<!--.*?-->", "", "\n".join(lines), flags=re.S)


def section_key(name: str) -> str:
    return re.sub(r"^\d+(?:\.\d+)*[.)]?[ \t]+", "", name.strip()).casefold()


def document_sections(body: str) -> dict[str, str]:
    """ATX sections outside fenced examples; parent sections include their children."""
    text = visible_markdown(body)
    headings = list(re.finditer(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$", text, re.M))
    result: dict[str, str] = {}
    for index, heading in enumerate(headings):
        end = next((other.start() for other in headings[index + 1:]
                    if len(other.group(1)) <= len(heading.group(1))), len(text))
        result[section_key(heading.group(2))] = text[heading.end():end].strip()
    return result


def validate_rule_shape(rules: Any, allow_phase: bool = True) -> None:
    keys = {"sections", "tables", "records", "semantic_criteria", "chapters", "forbidden_terms",
            "diagrams"}
    if allow_phase:
        keys.add("by_phase")
    if not isinstance(rules, dict) or set(rules) - keys:
        raise ValueError("Unknown or malformed content rule")
    for key in ("sections", "semantic_criteria", "chapters"):
        if not isinstance(rules.get(key, []), list) or any(
                not isinstance(value, str) or not value.strip() for value in rules.get(key, [])):
            raise ValueError(f"Content {key} must be a list of nonempty strings")
    for key, fields, minimum in (("tables", "columns", "min_rows"),
                                 ("records", "fields", "min_records")):
        if not isinstance(rules.get(key, []), list):
            raise ValueError(f"Content {key} must be a list")
        for rule in rules.get(key, []):
            if (not isinstance(rule, dict) or not isinstance(rule.get("section"), str) or
                    not rule["section"].strip() or not isinstance(rule.get(fields), list) or
                    not rule[fields] or any(not isinstance(value, str) or not value.strip()
                                           for value in rule[fields]) or
                    len(set(rule[fields])) != len(rule[fields]) or
                    type(rule.get(minimum, 1)) is not int or rule.get(minimum, 1) < 1):
                raise ValueError(f"Invalid content {key}; required records/rows cannot be disabled")
            if key == "records" and (not isinstance(rule.get("prefix"), str) or
                                    not re.fullmatch(r"[A-Z][A-Z0-9]*", rule["prefix"])):
                raise ValueError("Invalid content record prefix")
            if key == "records" and rule.get("diagram", "mermaid-flowchart") != "mermaid-flowchart":
                raise ValueError("Unknown content record diagram")
    diagrams = rules.get("diagrams", [])
    if not isinstance(diagrams, list) or any(
            not isinstance(rule, dict) or set(rule) != {"section", "type"} or
            not isinstance(rule["section"], str) or not rule["section"].strip() or
            rule["type"] != "mermaid-sequence" for rule in diagrams):
        raise ValueError("Invalid diagrams rule")
    forbidden = rules.get("forbidden_terms", [])
    if not isinstance(forbidden, list) or any(
            not isinstance(rule, dict) or set(rule) != {"section", "terms"} or
            not isinstance(rule["section"], str) or not rule["section"].strip() or
            not isinstance(rule["terms"], list) or not rule["terms"] or
            any(not isinstance(term, str) or not re.fullmatch(r"[A-Za-z]+", term)
                for term in rule["terms"]) for rule in forbidden):
        raise ValueError("Invalid forbidden_terms rule")
    phases = rules.get("by_phase", {})
    if not isinstance(phases, dict) or set(phases) - PHASES:
        raise ValueError("Unknown content-rule phase")
    for value in phases.values():
        validate_rule_shape(value, False)


def content_rules(contract: Json, phase: str | None) -> Json:
    base = contract.get("content_rules", {})
    validate_rule_shape(base)
    current = base.get("by_phase", {}).get(phase, {})
    return {key: base.get(key, []) + current.get(key, [])
            for key in ("sections", "tables", "records", "semantic_criteria", "chapters",
                         "forbidden_terms", "diagrams")}


def load_contracts(root: Path) -> Json:
    contracts: Json = json.loads((root / ".sdlc-kit/contracts/artifacts.json").read_text(encoding="utf-8"))[
        "contracts"]
    profiles: Json = {}
    policy_hash = ""
    guidance_hash = ""
    for contract in contracts.values():
        selected = contract.get("content_profile")
        if selected:
            if not profiles:
                document = json.loads((root / ".sdlc-kit/contracts/content-rules.json").read_text(encoding="utf-8"))
                if document.get("schema_version") != 1 or not isinstance(document.get("profiles"), dict):
                    raise ValueError("Invalid content-profile schema")
                profiles = document["profiles"]
                policy_hash = digest(root / ".sdlc-kit/contracts/content-rules.json")
                guidance_hash = digest(root / ".sdlc-kit/contracts/content-quality.md")
            names = [selected] if isinstance(selected, str) else selected
            combined: Json = {"by_phase": {}}
            for name in names:
                profile = profiles[name]
                validate_rule_shape(profile)
                for key in ("sections", "tables", "records", "semantic_criteria", "chapters",
                            "forbidden_terms", "diagrams"):
                    combined.setdefault(key, []).extend(profile.get(key, []))
                for phase, rules in profile.get("by_phase", {}).items():
                    target = combined["by_phase"].setdefault(phase, {})
                    for key, value in rules.items():
                        target.setdefault(key, []).extend(value)
            contract["content_rules"] = combined
            contract["content_policy_sha256"] = policy_hash
            contract["content_guidance_sha256"] = guidance_hash
            contract["required_sections"] = list(dict.fromkeys(
                contract.get("required_sections", []) + combined.get("sections", [])))
    return contracts


def contract_fingerprint(contract: Json) -> str:
    return hashlib.sha256(json.dumps(
        contract, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def filled(value: str) -> bool:
    return bool(value.strip()) and value.strip().casefold() not in {
        "n/a", "not applicable",
    } and not PLACEHOLDER.search(value) and not re.fullmatch(
        r"`?<[^>]+>`?|\.\.\.|…|-+", value.strip())


def table_cells(line: str) -> list[str]:
    # Escaped pipes and pipes in inline-code spans are cell contents, not separators.
    cells: list[str] = []
    current = ""
    code = 0
    index = 0
    line = line.strip().strip("|")
    while index < len(line):
        char = line[index]
        if char == "\\" and index + 1 < len(line):
            current += line[index + 1]
            index += 2
            continue
        if char == "`":
            end = index
            while end < len(line) and line[end] == "`":
                end += 1
            count = end - index
            if not code:
                code = count
            elif code == count:
                code = 0
            current += line[index:end]
            index = end
            continue
        if char == "|" and not code:
            cells.append(current.strip())
            current = ""
        else:
            current += char
        index += 1
    return cells + [current.strip()]


def record_fences(body: str, prefix: str) -> dict[str, list[tuple[str, str]]]:
    """Fenced blocks (language, content) under each `<prefix>-N` heading; outer fences win."""
    result: dict[str, list[tuple[str, str]]] = {}
    fence, language, current, level = "", "", "", 0
    block: list[str] = []
    for line in body.splitlines():
        marker = re.match(r"^\s{0,3}(`{3,}|~{3,})\s*([\w-]*)", line)
        if fence:
            if marker and marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence):
                fence = ""
                if current:
                    result[current].append((language, "\n".join(block)))
            else:
                block.append(line)
        elif marker:
            fence, language, block = marker.group(1), marker.group(2).casefold(), []
        else:
            heading = re.match(r"^(#{1,6})[ \t]+(.+)$", line)
            if not heading:
                continue
            found = re.match(rf"({re.escape(prefix)}-\d+)\b", heading.group(2), re.I)
            if found:
                current, level = found.group(1).casefold(), len(heading.group(1))
                result.setdefault(current, [])
            elif len(heading.group(1)) <= level:
                current = ""
    return result


def is_logic_flow(language: str, content: str) -> bool:
    """A Mermaid flowchart with steps and at least one decision branch."""
    lines = [line.strip() for line in content.splitlines()
             if line.strip() and not line.strip().startswith("%%")]
    if language != "mermaid" or not lines or not re.match(r"(flowchart|graph)\s+(TD|TB|LR|BT|RL)\b", lines[0]):
        return False
    rest = "\n".join(lines[1:])
    if PLACEHOLDER_TAG.search(rest):
        return False
    return bool(re.search(r"\b\w+\{[^}]+\}", rest)) and len(re.findall(r"-->|==>|-\.->", rest)) >= 2


def section_fences(body: str, section: str) -> list[tuple[str, str]]:
    """Fenced blocks (language, content) under one section and its subsections."""
    result: list[tuple[str, str]] = []
    fence, language, level = "", "", 0
    block: list[str] = []
    for line in body.splitlines():
        marker = re.match(r"^\s{0,3}(`{3,}|~{3,})\s*([\w-]*)", line)
        if fence:
            if marker and marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence):
                fence = ""
                if level:
                    result.append((language, "\n".join(block)))
            else:
                block.append(line)
        elif marker:
            fence, language, block = marker.group(1), marker.group(2).casefold(), []
        else:
            heading = re.match(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$", line)
            if not heading:
                continue
            if section_key(heading.group(2)) == section.casefold():
                level = len(heading.group(1))
            elif len(heading.group(1)) <= level:
                level = 0
    return result


def sequence_problem(content: str) -> str | None:
    """Why a Mermaid sequence diagram does not count, or None when it does."""
    content = re.sub(r"\A\s*---[ \t]*\n.*?\n[ \t]*---[ \t]*\n", "", content, flags=re.S)
    lines = [line.strip() for line in content.splitlines()
             if line.strip() and not line.strip().startswith("%%")]
    if not lines or lines[0].rstrip("; ") != "sequenceDiagram":
        return "not a sequenceDiagram"
    for line in lines:
        placeholder = PLACEHOLDER_TAG.search(line)
        if placeholder:
            return f"unfilled placeholder {placeholder[0]}"
    messages: list[tuple[str, str]] = []
    for line in lines[1:]:
        found = re.match(r"(?!note\b)([^:]+?)\s*--?(?:>>|>|x|\))\s*[+-]?\s*([^:]+?)\s*:\s*\S",
                         line, re.I)
        if found:
            messages.append((found[1], found[2]))
    if len(messages) < 2:
        return "fewer than two messages"
    if all(sender == receiver for sender, receiver in messages):
        return "no message between two participants"
    if "end" not in lines or not any(
            re.match(r"(alt|opt|break|critical)\b", line) for line in lines[1:]):
        return "no alt/opt/break/critical block closed by end"
    return None


def is_sequence_flow(language: str, content: str) -> bool:
    """A Mermaid sequence diagram between participants with at least one alternative path."""
    return language == "mermaid" and sequence_problem(content) is None


def not_applicable(sections: dict[str, str]) -> bool:
    found = re.search(r"^[ \t]*[-*][ \t]+Sequence diagram:[ \t]*N/A[ \t]*(?:—|–|-|:)[ \t]*(.+)$",
                      sections.get("applicability", ""), re.M | re.I)
    return found is not None and filled(found.group(1))


TEST_TYPES = {"e2e": "E2E", "e2e-full": "E2E full", "load": "Load"}
# What a build slice owes: one of each. The full suite, E2E and load belong to `/sdlc-test`.
BUILD_CHECKS = {"tests of the changed code": {"unit", "integration"},
                "build or compile": {"build", "compile", "typecheck"}}


def family(kind: Any) -> str:
    """`load-api` is a load run: projects name their evidence freely after the type."""
    return str(kind).split("-")[0]


def last_exits(state: Json) -> Json:
    return {str(item.get("kind")): item.get("exit_code") for item in state.get("evidence", [])}


def test_notes(root: Path, artifact: Json, word: str) -> dict[str, str]:
    """What a review says per test type: `- Load: NOT_RUN — <answer>` or `- Load: N/A — <reason>`."""
    path = contained(root, artifact["path"])
    section = document_sections(path.read_text(encoding="utf-8")).get("test execution", "") if path.is_file() else ""
    notes = {}
    for kind, label in TEST_TYPES.items():
        found = re.search(rf"^[ \t]*[-*][ \t]+{label}:[ \t]*`?{word}`?[ \t]*(?:—|–|-|:)[ \t]*(.+)$",
                          section, re.M | re.I)
        if found is not None and filled(found.group(1)):
            notes[kind] = found.group(1).strip()
    return notes


def left_out(root: Path, state: Json) -> dict[str, str]:
    """Test types the user chose not to run, with the answer. A failed last run stays a failure."""
    notes: dict[str, str] = {}
    for artifact in state["artifacts"]:
        if Path(artifact["path"]).name in {"08-review.md", "02-review.md"}:
            notes.update(test_notes(root, artifact, "NOT_RUN"))
    if "e2e" in notes:
        notes.setdefault("e2e-full", notes["e2e"])
    failed = {family(kind) for kind, code in last_exits(state).items() if code != 0}
    return {kind: answer for kind, answer in notes.items() if family(kind) not in failed}


def answer_for(kind: Any, chosen: dict[str, str]) -> str | None:
    """The user's answer when this evidence kind belongs to a type they left out."""
    if family(kind) == "e2e" and kind != "e2e":
        return chosen.get("e2e-full")
    return chosen.get(family(kind))


def skipped_results(root: Path, state: Json) -> dict[str, str]:
    """Results of the test types the user left out, also a pass that older code earned."""
    chosen, evidence = left_out(root, state), state.get("evidence", [])
    skipped = {}
    for item in state.get("results", []):
        index = item.get("evidence")
        kind = item.get("kind")
        if item.get("status") == "PASS":
            kind = evidence[index].get("kind") if type(index) is int and 0 <= index < len(evidence) else None
        answer = answer_for(kind, chosen) if item.get("status") in {"PASS", "NOT_RUN"} else None
        if answer is not None:
            skipped[item["id"]] = f"{item['id']} ({kind}): {answer}"
    return skipped


def verification_kinds(root: Path, state: Json) -> set[str]:
    """Test types a feature review leaves open: no N/A reason and no choice of the user."""
    if state.get("phase") != "verification":
        return set()
    current = state.get("phase_artifacts") or [item["id"] for item in state["artifacts"]]
    needed: set[str] = set()
    for artifact in state["artifacts"]:
        if artifact["id"] in current and Path(artifact["path"]).name == "08-review.md":
            needed |= {"e2e", "load"} - set(test_notes(root, artifact, "N/A"))
    kinds = [str(item.get("kind")) for item in state.get("evidence", [])]
    runs = {base: [kind for kind in kinds if family(kind) == base] for base in needed}
    return {base if base in runs[base] or not runs[base] else runs[base][-1]
            for base in needed - set(left_out(root, state))}


def build_kinds(state: Json, checks: list[Json]) -> set[str]:
    """Evidence a build slice owes: its own tests and a compile, whatever else the scope recorded."""
    exits = last_exits(state)
    declared = {kind for kind in state.get("required_evidence", []) if isinstance(kind, str)}
    owed: set[str] = set()
    for name, families in BUILD_CHECKS.items():
        recorded = [str(item.get("kind")) for item in state.get("evidence", [])
                    if family(item.get("kind")) in families]
        if not recorded:
            check(checks, "evidence", "missing-build-check",
                  f"{name}: record a run as {' or '.join(sorted(families))}", "BLOCKED")
        owed |= {kind for kind in declared if family(kind) in families}
        owed |= {kind for kind in recorded if exits[kind] != 0} | set(recorded[-1:])
    return owed


def validate_content(body: str, contract: Json, phase: str | None,
                     identity: str, checks: list[Json]) -> None:
    sections = document_sections(body)
    rules = content_rules(contract, phase)
    if rules["chapters"]:
        actual = re.findall(r"^##[ \t]+(\d+[.)]?[ \t]+.+?)[ \t]*#*[ \t]*$",
                            visible_markdown(body), re.M)
        if [value.casefold() for value in actual] != [
                value.casefold() for value in rules["chapters"]]:
            check(checks, "structural", "wrong-document-chapters", identity, "FAIL")
    for name in rules["sections"]:
        text = sections.get(name.casefold(), "")
        prose = re.sub(r"^#{1,6}[ \t]+.*$", "", text, flags=re.M)
        if not re.search(r"\w", prose):
            check(checks, "structural", "empty-required-section", f"{identity}: {name}", "FAIL")
    for rule in rules["tables"]:
        lines = sections.get(rule["section"].casefold(), "").splitlines()
        columns = [name.casefold() for name in rule["columns"]]
        found = False
        for index, line in enumerate(lines[:-1]):
            if not line.strip().startswith("|"):
                continue
            header = [name.casefold() for name in table_cells(line)]
            separator = table_cells(lines[index + 1])
            if (not set(columns).issubset(header) or len(separator) != len(header) or
                    not all(re.fullmatch(r":?-{3,}:?", cell.strip()) for cell in separator)):
                continue
            rows = []
            for row in lines[index + 2:]:
                if not row.strip().startswith("|"):
                    break
                rows.append(table_cells(row))
            if len(rows) < rule.get("min_rows", 1):
                break
            found = True
            if len(set(header)) != len(header) or any(
                    len(row) != len(header) or any(not filled(row[header.index(column)])
                                                  for column in columns) for row in rows):
                check(checks, "structural", "incomplete-content-table",
                      f"{identity}: {rule['section']}", "FAIL")
            break
        if not found:
            check(checks, "structural", "missing-content-table",
                  f"{identity}: {rule['section']}", "FAIL")
    for rule in rules["forbidden_terms"]:
        text = sections.get(rule["section"].casefold(), "")
        for term in rule["terms"]:
            if re.search(rf"\b{re.escape(term)}\b", text, re.I):
                check(checks, "structural", "vague-requirement-language",
                      f"{identity}: {rule['section']}: {term}", "FAIL")
    for rule in rules["diagrams"]:
        if not_applicable(sections):
            continue
        blocks = [content for language, content in section_fences(body, rule["section"])
                  if language == "mermaid" and "sequenceDiagram" in content]
        problems = [sequence_problem(content) for content in blocks]
        if not blocks:
            check(checks, "structural", "missing-sequence-diagram",
                  f"{identity}: {rule['section']}", "FAIL")
        elif None not in problems:
            check(checks, "structural", "invalid-sequence-diagram",
                  f"{identity}: {rule['section']}: {'; '.join(map(str, problems))}", "FAIL")
    for rule in rules["records"]:
        group = sections.get(rule["section"].casefold(), "")
        identifiers = re.findall(
            rf"^#{{1,6}}[ \t]+({re.escape(rule['prefix'])}-\d+)\b", group, re.M | re.I)
        if len({identity.casefold() for identity in identifiers}) != len(identifiers):
            check(checks, "structural", "duplicate-content-record",
                  f"{identity}: {rule['prefix']}", "FAIL")
        sections_in_group = document_sections(group)
        records = [(name, text) for name, text in sections_in_group.items()
                   if re.match(rf"^{re.escape(rule['prefix'])}-\d+\b", name, re.I)]
        if len(records) < rule.get("min_records", 1):
            check(checks, "structural", "missing-content-record",
                  f"{identity}: {rule['prefix']}", "FAIL")
        if rule.get("diagram"):
            for story, fences in record_fences(body, rule["prefix"]).items():
                if not any(is_logic_flow(*item) for item in fences):
                    check(checks, "structural", "missing-story-diagram",
                          f"{identity}: {story.upper()}", "FAIL")
        ids: set[str] = set()
        for name, text in records:
            record_id = re.match(r"[\w-]+", name)
            if record_id is None:
                continue
            if record_id[0] in ids:
                check(checks, "structural", "duplicate-content-record", f"{identity}: {name}", "FAIL")
            ids.add(record_id[0])
            for field in rule["fields"]:
                values = [first + "\n" + rest for first, rest in re.findall(
                    rf"^[ \t]*-[ \t]+{re.escape(field)}(?:[ \t]*\([^)\n]*\))?:[ \t]*(.*)$((?:\n[ \t]+\S.*|\n[ \t]*)*)",
                    text, re.M | re.I)]
                if len(values) != 1 or not filled(values[0]):
                    check(checks, "structural", "incomplete-content-record",
                          f"{identity}: {name}: {field}", "FAIL")


def validate_artifact(root: Path, artifact: Json, contracts: Json,
                      checks: list[Json], phase: str | None = None) -> str | None:
    path = contained(root, artifact["path"])
    if not path.is_file():
        check(checks, "structural", "missing-artifact", str(artifact["path"]), "FAIL")
        return None
    filename = Path(artifact["path"]).name
    allowed = DOCUMENT_CONTRACTS.get(filename)
    if filename in {"03-adr.md", "03-design.md"} and phase in {"architecture", "design", "interfaces"}:
        allowed = {"architecture", "feature-architecture"}
    if filename == "02-prd.md" and phase == "product":
        allowed = {"product", "feature-product"}
    if filename in {"09-ship.md", "03-ship.md"} and phase == "release":
        allowed = {"release"}
    if allowed is not None and artifact.get("contract") not in allowed:
        check(checks, "structural", "wrong-document-contract", artifact["path"], "FAIL")
    contract = contracts.get(str(artifact.get("contract", "")))
    if not isinstance(contract, dict):
        raise ValueError(f"Unknown artifact contract: {artifact.get('contract')}")
    text = path.read_text(encoding="utf-8")
    format_name = contract.get("format", "markdown")
    if format_name != "markdown":
        if format_name == "json":
            document = json.loads(text)
        elif format_name == "yaml":
            unique_yaml_keys(yaml.compose(text, Loader=yaml.SafeLoader))
            document = yaml.safe_load(text)
        elif format_name == "text":
            document = {}
        else:
            raise ValueError(f"Unsupported contract format: {format_name}")
        if (not isinstance(document, dict) or not text.strip() or
                (format_name != "text" and PLACEHOLDER.search(text))):
            raise ValueError(f"Invalid structured artifact: {artifact['id']}")
        for key in contract.get("required_keys", []):
            if key not in document:
                check(checks, "structural", "missing-structured-key",
                      f"{artifact['id']}: {key}", "FAIL")
        check(checks, "structural", "artifact-checked", artifact["id"])
        return digest(path)
    metadata, body = frontmatter(text)
    for key in contract.get("required_metadata", []):
        if key not in metadata or metadata[key] is None or metadata[key] == "":
            check(checks, "structural", "missing-metadata", f"{artifact['id']}: {key}", "FAIL")
    if metadata.get("id") != artifact["id"]:
        check(checks, "structural", "artifact-id-mismatch", artifact["id"], "FAIL")
    if metadata.get("status") not in STATUSES or artifact.get("status") not in STATUSES:
        check(checks, "structural", "invalid-status", artifact["id"], "FAIL")
    for key in ("dependencies", "traceability"):
        if metadata.get(key) != artifact.get(key, []):
            check(checks, "structural", "metadata-mismatch", f"{artifact['id']}: {key}", "FAIL")
    headings = set(document_sections(body))
    for section in contract.get("required_sections", []):
        if section_key(section) not in headings:
            check(checks, "structural", "missing-section", f"{artifact['id']}: {section}", "FAIL")
    if PLACEHOLDER.search(body):
        check(checks, "structural", "placeholder-content", artifact["id"], "FAIL")
    for link in re.findall(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", body):
        if link.startswith(("https://", "http://", "#", "mailto:")):
            continue
        target = (path.parent / link.split("#")[0]).resolve()
        if not target.is_relative_to(root.resolve()) or not target.exists():
            check(checks, "structural", "broken-artifact-link", f"{artifact['id']}: {link}", "FAIL")
    if contract.get("requires_acceptance_criteria"):
        if not document_sections(body).get("acceptance criteria", "").strip():
            check(checks, "structural", "missing-criteria", artifact["id"], "FAIL")
    validate_content(body, contract, phase, artifact["id"], checks)
    check(checks, "structural", "artifact-checked", artifact["id"])
    return digest(path)


def amendments(root: Path) -> list[Json]:
    """Accepted decisions that a new shared-document version leaves named scopes unaffected."""
    records = []
    folder = contained(root, ".sdlc/amendments")
    for path in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        record = json.loads(contained(root, f".sdlc/amendments/{path.name}").read_text(encoding="utf-8"))
        if (not isinstance(record, dict) or record.get("schema_version") != 1
                or record.get("decision") != "Accept"
                or any(not isinstance(record.get(key), str) or not record[key].strip()
                       for key in ("path", "from", "to", "summary", "timestamp", "source", "response_ref"))
                or any(not SHA256.fullmatch(record[key]) for key in ("from", "to"))
                or not isinstance(record.get("affects"), list)
                or not all(isinstance(scope, str) for scope in record["affects"])):
            raise ValueError(f"Malformed amendment: {path.name}")
        records.append(record)
    return records


def unaffected_versions(records: list[Json], scope: str, path: str, current: str) -> set[str]:
    """Versions of a shared document that are as good as the current one for this scope."""
    links = {(r["from"], r["to"]) for r in records if r["path"] == path}
    links -= {(r["from"], r["to"]) for r in records if r["path"] == path and scope in r["affects"]}
    versions = {current}
    while True:
        earlier = {old for old, new in links if new in versions} - versions
        if not earlier:
            return versions
        versions |= earlier


def valid_versions(root: Path, state: Json, hashes: Json) -> dict[str, set[str]]:
    records = amendments(root)
    return {a["id"]: unaffected_versions(records, state["scope"], a["path"], hashes[a["id"]])
            for a in state["artifacts"]
            if records and a.get("contract") in SHARED_CONTRACTS and a["id"] in hashes}


def is_current(identity: str, recorded: Any, hashes: Json,
               versions: dict[str, set[str]] | None = None) -> bool:
    return identity in hashes and (recorded == hashes[identity]
                                   or recorded in (versions or {}).get(identity, set()))


def snapshot_matches(recorded: Any, hashes: Json, versions: dict[str, set[str]] | None = None) -> bool:
    return isinstance(recorded, dict) and set(recorded) == set(hashes) and all(
        is_current(identity, value, hashes, versions) for identity, value in recorded.items())


def validate_acceptance(state: Json, hashes: Json, checks: list[Json],
                        versions: dict[str, set[str]] | None = None) -> None:
    approvals = state.get("approvals", [])
    artifacts = {a["id"]: a for a in state["artifacts"]}
    current_outputs = state.get("phase_artifacts", list(artifacts))
    if not isinstance(current_outputs, list) or not current_outputs or any(
            identity not in artifacts for identity in current_outputs):
        raise ValueError("phase_artifacts must identify a nonempty current output set")
    ancestors: dict[str, set[str]] = {}

    def dependencies(identity: str, visiting: set[str]) -> set[str]:
        if identity in visiting:
            raise ValueError(f"Artifact dependency cycle at {identity}")
        if identity not in artifacts:
            raise ValueError(f"Broken artifact reference: {identity}")
        if identity not in ancestors:
            result: set[str] = set()
            for parent in artifacts[identity]["dependencies"]:
                result.add(parent)
                result.update(dependencies(parent, visiting | {identity}))
            ancestors[identity] = result
        return ancestors[identity]

    valid: dict[str, bool] = {}
    for artifact in state.get("artifacts", []):
        identity = artifact["id"]
        parents = dependencies(identity, set())
        if artifact.get("contract") == "file":
            # Code, tests, config and logs are bound by evidence freshness (every evidence
            # entry must match the current hash of the whole artifact set), not by a
            # human approval of their bytes. Human Accept applies to document artifacts.
            valid[identity] = True
            check(checks, "acceptance", "evidence-bound-file", identity)
            continue
        matching = [record for record in approvals if identity in record.get("artifacts", {})]
        valid[identity] = False
        if not matching:
            check(checks, "acceptance", "missing-approval", identity, "BLOCKED")
            continue
        latest = matching[-1]
        if latest.get("decision") != "Accept":
            check(checks, "acceptance", "not-accepted", identity, "BLOCKED")
        elif not is_current(identity, latest["artifacts"].get(identity), hashes,
                            None if identity in current_outputs else versions):
            check(checks, "acceptance", "stale-approval", identity, "BLOCKED")
        elif not all(latest.get(key) for key in ("timestamp", "source", "response_ref")):
            check(checks, "acceptance", "missing-decision-provenance", identity, "BLOCKED")
        elif any(not is_current(parent, latest.get("dependencies", {}).get(parent), hashes, versions)
                 for parent in parents):
            check(checks, "acceptance", "stale-dependency", identity, "BLOCKED")
        elif artifact["status"] in {"REJECTED", "BLOCKED", "SUPERSEDED"}:
            check(checks, "acceptance", "not-accepted", identity, "BLOCKED")
        elif identity in current_outputs and latest.get("phase") != state["phase"]:
            check(checks, "acceptance", "missing-phase-approval", identity, "BLOCKED")
        else:
            valid[identity] = True
            check(checks, "acceptance", "accepted-snapshot", identity)
    for identity, parents in ancestors.items():
        if any(not valid[parent] for parent in parents):
            check(checks, "acceptance", "unaccepted-dependency", identity, "BLOCKED")


def state_shape(state: Any) -> None:
    if not isinstance(state, dict) or state.get("schema_version") != 1:
        raise ValueError("State must be an object with schema_version 1")
    for key in ("scope", "workflow", "phase"):
        if not isinstance(state.get(key), str) or not state[key].strip():
            raise ValueError(f"State requires {key}")
    if state["phase"] not in PHASES or state["workflow"].removeprefix("sdlc-") not in COMMANDS:
        raise ValueError("Unsupported workflow or phase")
    if state.get("profile") not in {"lightweight", "standard", "comprehensive"}:
        raise ValueError("Unknown profile")
    for key in ("artifacts", "approvals", "required_evidence", "evidence",
                "requirements", "test_cases", "tasks", "results"):
        if not isinstance(state.get(key, []), list):
            raise ValueError(f"{key} must be a list")
    if not state.get("artifacts"):
        raise ValueError("At least one artifact is required")
    seen: set[str] = set()
    for key in ("artifacts", "requirements", "test_cases", "tasks", "results"):
        for item in state.get(key, []):
            if not isinstance(item, dict) or not isinstance(item.get("id"), str):
                raise ValueError(f"{key} entries require a string id")
            identity = item["id"]
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]*", identity):
                raise ValueError(f"Invalid identifier: {identity}")
            if identity in seen:
                raise ValueError(f"Duplicate identifier: {identity}")
            seen.add(identity)
    for artifact in state["artifacts"]:
        for key in ("dependencies", "traceability"):
            if not isinstance(artifact.get(key), list) or not all(
                    isinstance(value, str) for value in artifact[key]):
                raise ValueError(f"Artifact {key} must be a list of identifiers")
    for requirement in state.get("requirements", []):
        for key in ("acceptance_criteria", "tests", "tasks", "sources", "results"):
            values = requirement.get(key)
            if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
                raise ValueError(f"Requirement {key} must be a list of strings")


def validate_review_and_evidence(root: Path, state: Json, hashes: Json,
                                 checks: list[Json], contracts: Json | None = None,
                                 versions: dict[str, set[str]] | None = None,
                                 source_fresh: Callable[[str, Any], bool] | None = None) -> None:
    def unchanged_on_disk(path: str, recorded: Any) -> bool:
        return contained(root, path).is_file() and recorded == digest(contained(root, path))

    source_fresh = source_fresh or unchanged_on_disk
    semantic = state.get("semantic_review", {})
    status = semantic.get("status")
    if status != "PASS" or not semantic.get("notes"):
        check(checks, "semantic", "semantic-review", "Explicit semantic review is required",
              "FAIL" if status == "FAIL" else "BLOCKED")
    elif not snapshot_matches(semantic.get("artifact_hashes"), hashes, versions):
        check(checks, "semantic", "stale-semantic-review", "Review snapshots differ", "BLOCKED")
    else:
        check(checks, "semantic", "semantic-review", "Recorded review matches current snapshots")
    if contracts is None:
        contracts = load_contracts(root)
    reviews = semantic.get("artifact_reviews", {})
    for artifact in state["artifacts"]:
        phase = state["phase"] if artifact["id"] in state.get(
            "phase_artifacts", [item["id"] for item in state["artifacts"]]) else None
        rules = content_rules(contracts[artifact["contract"]], phase)
        criteria = rules["semantic_criteria"]
        if not criteria:
            continue
        expected_contract = contract_fingerprint(contracts[artifact["contract"]])
        reviewed_contract = semantic.get("contract_hashes", {}).get(artifact["id"])
        if reviewed_contract != expected_contract:
            check(checks, "semantic", "stale-semantic-contract",
                  f"{artifact['id']}: content contract was not reviewed at its current hash",
                  "BLOCKED")
        path = contained(root, artifact["path"])
        sections = document_sections(path.read_text(encoding="utf-8")) if path.is_file() else {}
        for criterion in criteria:
            entry = reviews.get(artifact["id"], {}).get(criterion)
            if not isinstance(entry, dict):
                check(checks, "semantic", "missing-semantic-criterion",
                      f"{artifact['id']}: {criterion}", "BLOCKED")
            elif (not isinstance(entry.get("rationale"), str) or
                  not entry["rationale"].strip() or not isinstance(entry.get("sections"), list) or
                  entry["rationale"].strip().casefold().rstrip(".!") in {
                      "reviewed", "checked", "pass", "ok", "yes", "looks good", "n/a",
                      "not applicable", "sufficient",
                  } or
                  not entry["sections"] or any(not isinstance(section, str) or
                      section_key(section) not in sections for section in entry["sections"])):
                check(checks, "semantic", "invalid-semantic-criterion",
                      f"{artifact['id']}: {criterion}", "BLOCKED")
            elif entry.get("status") != "PASS":
                check(checks, "semantic", "unresolved-semantic-criterion",
                      f"{artifact['id']}: {criterion}",
                      "FAIL" if entry.get("status") == "FAIL" else "BLOCKED")
    evidence = state.get("evidence", [])
    source_paths = {path for req in state.get("requirements", []) for path in req.get("sources", [])}
    skipped = skipped_results(root, state)
    source_paths.update(test["path"] for test in state.get("test_cases", [])
                        if test.get("result_id") not in skipped)
    source_paths.update(state.get("source_files", []))
    building = state["phase"] == "implementation"
    undecided = verification_kinds(root, state)
    chosen = left_out(root, state)
    required_kinds = {kind for kind in state.get("required_evidence", []) if answer_for(kind, chosen) is None}
    required_kinds |= undecided
    for result in state.get("results", []):
        index = result.get("evidence")
        if result["id"] not in skipped and type(index) is int and 0 <= index < len(evidence):
            required_kinds.add(evidence[index].get("kind"))
    if building:
        required_kinds = build_kinds(state, checks)
    for kind in sorted(required_kinds):
        if not isinstance(kind, str) or not kind:
            raise ValueError("Evidence kinds must be nonempty strings")
        matches = [e for e in evidence if e.get("kind") == kind]
        if kind in undecided and (not matches or matches[-1].get("exit_code") == 0 and any(
                not source_fresh(path, matches[-1].get("source_hashes", {}).get(path))
                for path in source_paths)):
            check(checks, "evidence", "missing-test-choice",
                  f"{kind}: no result on this version. It runs only if the user chose it: ask, unless the prompt said so. If they "
                  f"did not, write `- {TEST_TYPES[family(kind)]}: NOT_RUN — <the user's answer>` under Test execution",
                  "BLOCKED")
            continue
        if not matches:
            check(checks, "evidence", "missing-evidence", kind, "BLOCKED")
            continue
        latest = matches[-1]
        if type(latest.get("exit_code")) is not int or latest["exit_code"] != 0:
            check(checks, "evidence", "failed-evidence", kind, "FAIL")
        elif not isinstance(latest.get("command"), str) or not latest["command"].strip():
            check(checks, "evidence", "missing-evidence-command", kind, "FAIL")
        elif not snapshot_matches(latest.get("artifact_hashes"), hashes, versions):
            check(checks, "evidence", "stale-evidence", kind, "BLOCKED")
        elif any(not source_fresh(path, latest.get("source_hashes", {}).get(path))
                 for path in source_paths):
            check(checks, "evidence", "stale-source-evidence", kind, "BLOCKED")
        else:
            output = contained(root, latest.get("output_path"))
            if not output.is_file() or not output.stat().st_size:
                check(checks, "evidence", "missing-evidence-output", kind, "BLOCKED")
            else:
                check(checks, "evidence", "engineering-evidence", kind)


def validate_traceability(root: Path, state: Json, checks: list[Json]) -> None:
    requirements = state.get("requirements", [])
    tasks = {item["id"] for item in state.get("tasks", [])}
    tests = {item["id"]: item for item in state.get("test_cases", [])}
    skipped = skipped_results(root, state)
    results = {item["id"]: item for item in state.get("results", [])}
    identities = {item["id"] for key in ("artifacts", "requirements", "test_cases", "tasks", "results")
                  for item in state.get(key, [])}
    for artifact in state["artifacts"]:
        for identity in artifact["traceability"]:
            if identity not in identities:
                check(checks, "structural", "broken-traceability", identity, "FAIL")
    test_phase = state["phase"] in {
        "test-design", "planning", "implementation", "verification", "code-review",
        "security", "performance", "completion", "release", "refactoring",
    }
    delivery_phase = state["phase"] in {
        "verification", "code-review", "completion", "release", "refactoring",
    }
    if delivery_phase and not requirements:
        check(checks, "structural", "missing-requirements",
              "Verification/delivery needs in-scope requirements", "FAIL")
    for requirement in requirements:
        identity = requirement["id"]
        criteria = requirement.get("acceptance_criteria", [])
        if not criteria or not all(isinstance(c, str) and c.strip() and not PLACEHOLDER.search(c)
                                   for c in criteria):
            check(checks, "structural", "missing-criteria", identity, "FAIL")
        for key, known in (("tests", set(tests)), ("tasks", tasks), ("results", set(results))):
            references = requirement.get(key, [])
            if not isinstance(references, list) or any(r not in known for r in references):
                check(checks, "structural", "broken-traceability", f"{identity}: {key}", "FAIL")
            elif not references and (test_phase if key == "tests" else delivery_phase):
                check(checks, "structural", "missing-coverage", f"{identity}: {key}", "FAIL")
        if delivery_phase and not requirement.get("sources"):
            check(checks, "structural", "missing-source-mapping", identity, "FAIL")
        for value in requirement.get("sources", []):
            if not contained(root, value).is_file():
                check(checks, "structural", "broken-source-mapping", value, "FAIL")
    for identity, test in tests.items():
        if test.get("result_id") not in skipped and not contained(root, test.get("path")).is_file():
            check(checks, "structural", "missing-test-file", identity, "FAIL")
        if delivery_phase and test.get("result_id") not in results:
            check(checks, "structural", "missing-test-result", identity, "FAIL")
    for requirement in requirements:
        if requirement.get("results") and set(requirement["results"]) <= set(skipped):
            check(checks, "evidence", "not-measured", requirement["id"], "NOT_RUN")
    for identity, result in results.items():
        if identity in skipped:
            check(checks, "evidence", "not-run-by-choice", skipped[identity], "NOT_RUN")
            continue
        if result.get("status") == "NOT_RUN":
            check(checks, "evidence", "unexplained-not-run",
                  f"{identity}: only a test type the user left out in the review may stay NOT_RUN", "FAIL")
            continue
        index = result.get("evidence")
        if type(index) is not int or not 0 <= index < len(state.get("evidence", [])):
            check(checks, "evidence", "missing-result-evidence", identity, "FAIL")
        elif state["phase"] == "implementation" and not any(
                family(state["evidence"][index].get("kind")) in kinds for kinds in BUILD_CHECKS.values()):
            continue  # a full, E2E or load run: judged again in /sdlc-test
        elif result.get("status") != "PASS" or state["evidence"][index].get("exit_code") != 0:
            check(checks, "evidence", "failed-test-result", identity, "FAIL")


ID_OWNERS = {"FR": "05-srs.md", "NFR": "05-srs.md", "EC": "05-srs.md", "UC": "05-srs.md",
             "RULE": "05-srs.md", "BR": "02-prd.md", "PR": "02-prd.md", "US": "02-prd.md",
             "ADR": "03-adr.md", "EPIC": "04-epics.md", "STORY": "04-epics.md",
             "TC": "06-testcases.md", "TASK": "07-impl-plan.md"}
ID_PATTERN = re.compile(r"\b(" + "|".join(ID_OWNERS) + r")-(\d+)\b")


def validate_cross_references(root: Path, state: Json, checks: list[Json]) -> None:
    """Every ID cited in a feature document must be defined where its prefix is owned.

    Only checked when the owning document is part of the project, so a document that
    cites a phase not yet written is not penalised."""
    by_name: dict[str, tuple[Path, str]] = {}
    for artifact in state.get("artifacts", []):
        path = contained(root, artifact["path"])
        name = "03-adr.md" if path.name == "03-design.md" else path.name
        if name in set(ID_OWNERS.values()) and path.is_file():
            by_name[name] = (path, visible_markdown(path.read_text(encoding="utf-8")))
    defined: dict[str, set[str]] = {}
    for name, (_, body) in by_name.items():
        found = set()
        for line in body.splitlines():
            head = re.match(r"^[ \t]*(?:#{1,6}[ \t]+|[-*][ \t]+|\|[ \t]*)?\**((?:" +
                            "|".join(ID_OWNERS) + r")-\d+)\b", line)
            if head:
                found.add(head.group(1))
        defined[name] = found
    for name, (_, body) in by_name.items():
        missing = sorted({f"{m.group(1)}-{m.group(2)}" for m in ID_PATTERN.finditer(body)
                          if ID_OWNERS[m.group(1)] in by_name and
                          f"{m.group(1)}-{m.group(2)}" not in defined[ID_OWNERS[m.group(1)]]})
        for identifier in missing:
            check(checks, "structural", "dangling-identifier", f"{name}: {identifier}", "FAIL")


def sibling(name: str) -> Any:
    """Load a script that ships next to this validator."""
    spec = importlib.util.spec_from_file_location(
        f"sdlc_{name}", Path(__file__).resolve().with_name(f"{name}.py"))
    if spec is None or spec.loader is None:
        raise ValueError(f"{name}.py is missing from the kit")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def already_accepted(root: Path, state: Json) -> bool:
    """This phase was accepted for exactly these bytes, so newer process gates do not apply."""
    artifacts = {a["id"]: a for a in state.get("artifacts", [])}
    current = state.get("phase_artifacts") or list(artifacts)
    hashes: Json = {}
    for identity in current:
        path = contained(root, artifacts[identity]["path"])
        if not path.is_file():
            return False
        hashes[identity] = digest(path)
    return bool(hashes) and any(
        approval.get("decision") == "Accept" and approval.get("phase") == state.get("phase")
        and all(str(approval.get("artifacts", {}).get(i, "")).removeprefix("sha256:") == value
                for i, value in hashes.items())
        for approval in state.get("approvals", []))


def validate_code_graph(root: Path, state: Json, checks: list[Json]) -> None:
    if already_accepted(root, state):
        return
    for code, message in sibling("code_graph").gate(root, state):
        check(checks, "structural", code, message, "FAIL")


def validate_task_branch(root: Path, state: Json, checks: list[Json]) -> None:
    if already_accepted(root, state):
        return
    for code, message in sibling("git_branch").gate(root, state):
        check(checks, "structural", code, message, "FAIL")


def state_fingerprint(state: Json) -> str:
    return hashlib.sha256(json.dumps(state, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def load_closure(root: Path, scope: str) -> Json | None:
    """The record `scope.py close` wrote after the user agreed to close this scope."""
    if not SCOPE_NAME.fullmatch(scope):
        return None
    path = contained(root, f".sdlc/closed/{scope}.json")
    if not path.exists():
        return None
    record = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(record, dict) or record.get("schema_version") != 1
            or record.get("scope") != scope or not isinstance(record.get("documents"), dict)
            or not record["documents"] or not isinstance(record.get("gaps"), list)
            or any(not isinstance(record.get(key), str) or not record[key].strip()
                   for key in ("closed_at", "source", "response_ref", "state_sha256"))):
        raise ValueError(f"Malformed closure record for {scope}")
    return record


def validate_closed(root: Path, state: Json, closure: Json, checks: list[Json]) -> None:
    """Judge a closed scope by its accepted snapshot; later code and rules are other scopes' work."""
    if state_fingerprint(state) != closure["state_sha256"]:
        check(checks, "closure", "closure-outdated",
              "State changed after closing: run scope.py reopen, then continue the scope", "BLOCKED")
    for name, recorded in closure["documents"].items():
        path = contained(root, name)
        if not path.is_file() or digest(path) != recorded:
            check(checks, "closure", "closed-document-changed",
                  f"{name}: restore it, or run scope.py reopen", "BLOCKED")
    if not checks:
        check(checks, "closure", "closed-scope",
              f"Closed {closure['closed_at']}: {closure['response_ref']}")
        for gap in closure["gaps"]:
            check(checks, "closure", "closed-with-gap", f"Known at closing: {gap}")
        for item in closure.get("not_run", []):
            check(checks, "closure", "closed-not-run", f"Left out by the user: {item}", "NOT_RUN")


def validate_project(root: Path, state: Any, framework_root: Path | None = None) -> Json:
    checks: list[Json] = []
    try:
        state_shape(state)
        closure = load_closure(root, state["scope"])
        if closure is not None:
            validate_closed(root, state, closure, checks)
            return report(checks)
        contracts = load_contracts(root if framework_root is None else framework_root)
        hashes: Json = {}
        paths: set[Path] = set()
        aggregate_dirs: set[Path] = set()
        for artifact in state["artifacts"]:
            value = artifact["path"]
            if not isinstance(value, str):
                raise ValueError("Artifact path must be a string")
            recorded = Path(value)
            if recorded.name not in {"03-adr.md", "03-design.md"}:
                continue
            contained(root, value)
            directory = contained(root, str(recorded.parent))
            component = root
            for part in recorded.parent.parts:
                component = component / part
                if component.is_symlink():
                    raise ValueError(f"Unsafe design directory: {recorded.parent}")
            aggregate_dirs.add(directory)
        for directory in aggregate_dirs:
            homes = [directory / "03-adr.md", directory / "03-design.md"]
            if any(home.is_symlink() for home in homes):
                check(checks, "structural", "unsafe-design-home", str(directory), "FAIL")
            elif all(home.is_file() for home in homes):
                check(checks, "structural", "conflicting-design-homes", str(directory), "FAIL")
        for artifact in state.get("artifacts", []):
            path = contained(root, artifact["path"])
            if path in paths:
                raise ValueError(f"Multiple artifact IDs for the same file: {artifact['path']}")
            paths.add(path)
            phase = state["phase"] if artifact["id"] in state.get(
                "phase_artifacts", [item["id"] for item in state["artifacts"]]) else None
            fingerprint = validate_artifact(root, artifact, contracts, checks, phase)
            if fingerprint:
                hashes[artifact["id"]] = fingerprint
        if already_accepted(root, state):
            checks[:] = [item for item in checks if item["code"] not in {"missing-sequence-diagram",
                                                            "invalid-sequence-diagram"}]
        versions = valid_versions(root, state, hashes)
        validate_acceptance(state, hashes, checks, versions)
        validate_review_and_evidence(root, state, hashes, checks, contracts, versions)
        validate_traceability(root, state, checks)
        validate_cross_references(root, state, checks)
        validate_code_graph(root, state, checks)
        validate_task_branch(root, state, checks)
        check(checks, "structural", "contracts", f"Loaded {len(contracts)} artifact contracts")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError,
            yaml.YAMLError) as error:
        check(checks, "structural", "invalid-input", str(error), "FAIL")
    return report(checks)


def validate_framework(root: Path) -> Json:
    checks: list[Json] = []
    try:
        commands = json.loads((root / ".sdlc-kit/workflows/catalog.json").read_text(encoding="utf-8"))["commands"]
        phases = json.loads((root / ".sdlc-kit/contracts/phases.json").read_text(encoding="utf-8"))["phases"]
        phase_ids = [phase["id"] for phase in phases]
        command_ids = [command["id"] for command in commands]
        if set(phase_ids) != PHASES or len(phase_ids) != len(PHASES):
            raise ValueError("Catalog must define every canonical phase exactly once")
        if set(command_ids) != {f"sdlc-{name}" for name in COMMANDS} or len(command_ids) != len(COMMANDS):
            raise ValueError("Catalog must define every public command exactly once")
        resources = [".sdlc-kit/workflows/README.md", ".sdlc-kit/gates/phase-gate.md"]
        for command in commands:
            if not command["phases"] or any(phase not in PHASES for phase in command["phases"]):
                raise ValueError(f"Unknown or empty phase list: {command['id']}")
            resources.extend([
                command["workflow"],
                f".claude/skills/{command['id']}/SKILL.md",
                f".opencode/commands/{command['id']}.md",
            ])
        for phase in phases:
            resources.append(f".sdlc-kit/workflows/phases/{phase['id']}.md")
            resources.append(phase["checkpoint"])
            resources.extend(f".claude/skills/{name}/SKILL.md"
                             for name in phase["skills"] + phase.get("conditional_skills", []))
        contracts = load_contracts(root)
        outputs = json.loads((root / ".sdlc-kit/contracts/output-map.json").read_text(encoding="utf-8"))
        for kind, count in (("feature", 9), ("hotfix", 3)):
            documents = outputs[kind]["markdown_files"]
            if len(documents) != count or len({doc["path"] for doc in documents}) != count:
                raise ValueError(f"Invalid {kind} output count or duplicate path")
            if [doc["path"] for doc in documents] != OUTPUT_FILENAMES[kind]:
                raise ValueError(f"Invalid {kind} document order or filenames")
            for doc in documents:
                if doc["contract"] not in contracts or any(p not in PHASES for p in doc["phases"]):
                    raise ValueError(f"Invalid output contract or phase: {doc['path']}")
                contract = contracts[doc["contract"]]
                if not contract.get("content_rules"):
                    raise ValueError(f"Missing content profile: {doc['path']}")
                template = contained(root, doc["template"])
                if template.is_file():
                    headings = document_sections(template.read_text(encoding="utf-8"))
                    required = list(contract["required_sections"])
                    for rules in contract["content_rules"].get("by_phase", {}).values():
                        required.extend(rules.get("sections", []))
                    if any(name.casefold() not in headings for name in required):
                        raise ValueError(f"Template does not cover content sections: {doc['template']}")
                resources.append(doc["template"])
        for resource in resources:
            if not contained(root, resource).is_file():
                raise ValueError(f"Missing framework resource: {resource}")
        check(checks, "structural", "catalog-checked", "37 commands, 22 phases and 9/3 output mappings")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        check(checks, "structural", "invalid-catalog", str(error), "FAIL")
    skills = sorted((root / ".claude/skills").glob("sdlc-*/SKILL.md"))
    if not skills:
        check(checks, "structural", "missing-skills", "No SDLC skills discovered", "FAIL")
    for path in skills:
        try:
            metadata, body = frontmatter(path.read_text(encoding="utf-8"))
            name = metadata.get("name", "")
            if not isinstance(name, str) or not re.fullmatch(
                    r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64 or name != path.parent.name:
                check(checks, "structural", "invalid-skill-name", str(path), "FAIL")
            description = metadata.get("description")
            if not isinstance(description, str) or not 1 <= len(description.strip()) <= 1024:
                check(checks, "structural", "invalid-skill-description", str(path), "FAIL")
            if len(body.splitlines()) > 500:
                check(checks, "structural", "oversized-skill", str(path), "FAIL")
            for link in re.findall(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", body):
                if link.startswith(("https://", "http://", "#", "mailto:")):
                    continue
                target = (path.parent / link.split("#")[0]).resolve()
                if not target.is_relative_to(root.resolve()) or not target.exists():
                    check(checks, "structural", "broken-local-link", f"{path}: {link}", "FAIL")
            check(checks, "structural", "skill-checked", path.parent.name)
        except (OSError, ValueError, TypeError, yaml.YAMLError) as error:
            check(checks, "structural", "invalid-skill", f"{path}: {error}", "FAIL")
    provenance_path = root / ".sdlc-kit/references/provenance.json"
    if provenance_path.is_file():
        try:
            provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
            for asset in provenance["assets"]:
                path = contained(root, asset["local_path"])
                if not path.is_file() or digest(path) != asset["local_sha256"]:
                    check(checks, "structural", "provenance-mismatch", asset["local_path"], "FAIL")
            for asset in provenance["wrapper_hashes"]:
                path = contained(root, asset["path"])
                if not path.is_file() or digest(path) != asset["sha256"]:
                    check(checks, "structural", "provenance-mismatch", asset["path"], "FAIL")
            check(checks, "structural", "provenance-checked", "Local source/wrapper snapshots checked")
        except (OSError, ValueError, KeyError, TypeError) as error:
            check(checks, "structural", "invalid-provenance", str(error), "FAIL")
    else:
        check(checks, "structural", "missing-provenance", "Pinned upstream records required", "FAIL")
    return report(checks)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path("."))
    parser.add_argument("--state")
    parser.add_argument("--framework-root", type=Path,
                        help="Read shared contracts from this explicit root; do not copy the kit into the app")
    parser.add_argument("--framework", action="store_true",
                        help="Validate pack structure, not project approval")
    parser.add_argument("--version", action="version", version=f"sdlc-kit {kit_version()}")
    args = parser.parse_args()
    try:
        if args.framework:
            result = validate_framework(args.project if args.framework_root is None
                                        else args.framework_root)
        else:
            if args.state is None:
                parser.error("--state or --framework is required")
            state = json.loads(contained(args.project, args.state).read_text(encoding="utf-8"))
            result = validate_project(args.project, state, args.framework_root)
    except (OSError, ValueError, TypeError) as error:
        result = report([dict(category="structural", code="invalid-input",
                              message=str(error), outcome="FAIL")])
    print(json.dumps(result, indent=2))
    return 0 if result["outcome"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
