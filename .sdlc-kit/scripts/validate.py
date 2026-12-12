"""Read-only SDLC artifact checks. Not an execution or approval-writing engine."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
from typing import Any

import yaml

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
        "01-discovery.md", "02-prd.md", "03-srs.md", "04-adr.md", "05-epics.md",
        "06-testcases.md", "07-impl-plan.md", "08-review.md", "09-ship.md",
    ],
    "hotfix": ["01-analysis.md", "02-review.md", "03-ship.md"],
}
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME)\b|\{\{[^}]+\}\}|<insert[^>]*>", re.I)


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


def validate_artifact(root: Path, artifact: Json, contracts: Json,
                      checks: list[Json]) -> str | None:
    path = contained(root, artifact["path"])
    if not path.is_file():
        check(checks, "structural", "missing-artifact", str(artifact["path"]), "FAIL")
        return None
    contract = contracts.get(str(artifact.get("contract", "")))
    if not isinstance(contract, dict):
        raise ValueError(f"Unknown artifact contract: {artifact.get('contract')}")
    text = path.read_text()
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
        if not isinstance(document, dict) or not text.strip() or PLACEHOLDER.search(text):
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
    headings = {match.group(1).strip().casefold() for match in
                re.finditer(r"^#{1,6}\s+(.+?)\s*#*\s*$", body, re.M)}
    for section in contract.get("required_sections", []):
        if section.casefold() not in headings:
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
        section_match = re.search(
            r"^#{1,6}[ \t]+Acceptance criteria[ \t]*\n(.*?)(?=^#{1,6}[ \t]|\Z)",
            body, re.M | re.S | re.I)
        if section_match is None or not section_match.group(1).strip():
            check(checks, "structural", "missing-criteria", artifact["id"], "FAIL")
    check(checks, "structural", "artifact-checked", artifact["id"])
    return digest(path)


def validate_acceptance(state: Json, hashes: Json, checks: list[Json]) -> None:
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
        matching = [record for record in approvals if identity in record.get("artifacts", {})]
        valid[identity] = False
        if not matching:
            check(checks, "acceptance", "missing-approval", identity, "BLOCKED")
            continue
        latest = matching[-1]
        if latest.get("decision") != "Accept":
            check(checks, "acceptance", "not-accepted", identity, "BLOCKED")
        elif latest["artifacts"].get(identity) != hashes.get(identity) or identity not in hashes:
            check(checks, "acceptance", "stale-approval", identity, "BLOCKED")
        elif not all(latest.get(key) for key in ("timestamp", "source", "response_ref")):
            check(checks, "acceptance", "missing-decision-provenance", identity, "BLOCKED")
        elif any(latest.get("dependencies", {}).get(parent) != hashes.get(parent)
                 or parent not in hashes for parent in parents):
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
                                 checks: list[Json]) -> None:
    semantic = state.get("semantic_review", {})
    status = semantic.get("status")
    if status != "PASS" or not semantic.get("notes"):
        check(checks, "semantic", "semantic-review", "Explicit semantic review is required",
              "FAIL" if status == "FAIL" else "BLOCKED")
    elif semantic.get("artifact_hashes") != hashes:
        check(checks, "semantic", "stale-semantic-review", "Review snapshots differ", "BLOCKED")
    else:
        check(checks, "semantic", "semantic-review", "Recorded review matches current snapshots")
    evidence = state.get("evidence", [])
    source_paths = {path for req in state.get("requirements", []) for path in req.get("sources", [])}
    source_paths.update(test["path"] for test in state.get("test_cases", []))
    source_paths.update(state.get("source_files", []))
    required_kinds = set(state.get("required_evidence", []))
    for result in state.get("results", []):
        index = result.get("evidence")
        if type(index) is int and 0 <= index < len(evidence):
            required_kinds.add(evidence[index].get("kind"))
    for kind in sorted(required_kinds):
        if not isinstance(kind, str) or not kind:
            raise ValueError("Evidence kinds must be nonempty strings")
        matches = [e for e in evidence if e.get("kind") == kind]
        if not matches:
            check(checks, "evidence", "missing-evidence", kind, "BLOCKED")
            continue
        latest = matches[-1]
        if type(latest.get("exit_code")) is not int or latest["exit_code"] != 0:
            check(checks, "evidence", "failed-evidence", kind, "FAIL")
        elif not isinstance(latest.get("command"), str) or not latest["command"].strip():
            check(checks, "evidence", "missing-evidence-command", kind, "FAIL")
        elif latest.get("artifact_hashes") != hashes:
            check(checks, "evidence", "stale-evidence", kind, "BLOCKED")
        elif any(not contained(root, path).is_file()
                 or latest.get("source_hashes", {}).get(path) != digest(contained(root, path))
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
        if not contained(root, test.get("path")).is_file():
            check(checks, "structural", "missing-test-file", identity, "FAIL")
        if delivery_phase and test.get("result_id") not in results:
            check(checks, "structural", "missing-test-result", identity, "FAIL")
    for identity, result in results.items():
        index = result.get("evidence")
        if type(index) is not int or not 0 <= index < len(state.get("evidence", [])):
            check(checks, "evidence", "missing-result-evidence", identity, "FAIL")
        elif result.get("status") != "PASS" or state["evidence"][index].get("exit_code") != 0:
            check(checks, "evidence", "failed-test-result", identity, "FAIL")


def validate_project(root: Path, state: Any) -> Json:
    checks: list[Json] = []
    try:
        state_shape(state)
        contracts = json.loads((root / ".sdlc-kit/contracts/artifacts.json").read_text())["contracts"]
        hashes: Json = {}
        paths: set[Path] = set()
        for artifact in state.get("artifacts", []):
            path = contained(root, artifact["path"])
            if path in paths:
                raise ValueError(f"Multiple artifact IDs for the same file: {artifact['path']}")
            paths.add(path)
            fingerprint = validate_artifact(root, artifact, contracts, checks)
            if fingerprint:
                hashes[artifact["id"]] = fingerprint
        validate_acceptance(state, hashes, checks)
        validate_review_and_evidence(root, state, hashes, checks)
        validate_traceability(root, state, checks)
        check(checks, "structural", "contracts", f"Loaded {len(contracts)} artifact contracts")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError,
            yaml.YAMLError) as error:
        check(checks, "structural", "invalid-input", str(error), "FAIL")
    return report(checks)


def validate_framework(root: Path) -> Json:
    checks: list[Json] = []
    try:
        commands = json.loads((root / ".sdlc-kit/workflows/catalog.json").read_text())["commands"]
        phases = json.loads((root / ".sdlc-kit/contracts/phases.json").read_text())["phases"]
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
        contracts = json.loads((root / ".sdlc-kit/contracts/artifacts.json").read_text())["contracts"]
        outputs = json.loads((root / ".sdlc-kit/contracts/output-map.json").read_text())
        for kind, count in (("feature", 9), ("hotfix", 3)):
            documents = outputs[kind]["markdown_files"]
            if len(documents) != count or len({doc["path"] for doc in documents}) != count:
                raise ValueError(f"Invalid {kind} output count or duplicate path")
            if [doc["path"] for doc in documents] != OUTPUT_FILENAMES[kind]:
                raise ValueError(f"Invalid {kind} document order or filenames")
            for doc in documents:
                if doc["contract"] not in contracts or any(p not in PHASES for p in doc["phases"]):
                    raise ValueError(f"Invalid output contract or phase: {doc['path']}")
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
            metadata, body = frontmatter(path.read_text())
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
            provenance = json.loads(provenance_path.read_text())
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
    parser.add_argument("--framework", action="store_true",
                        help="Validate pack structure, not project approval")
    args = parser.parse_args()
    try:
        if args.framework:
            result = validate_framework(args.project)
        else:
            if args.state is None:
                parser.error("--state or --framework is required")
            state = json.loads(contained(args.project, args.state).read_text())
            result = validate_project(args.project, state)
    except (OSError, ValueError, TypeError) as error:
        result = report([dict(category="structural", code="invalid-input",
                              message=str(error), outcome="FAIL")])
    print(json.dumps(result, indent=2))
    return 0 if result["outcome"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
