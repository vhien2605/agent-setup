#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

let args = process.argv.slice(2);
const scripts = {context: "context.py", "agent-rules": "agent_rules.py", "code-graph": "code_graph.py", scope: "scope.py"};
if (Object.hasOwn(scripts, args[0])) {
  const script = fileURLToPath(new URL(`../scripts/${scripts[args[0]]}`, import.meta.url));
  const result = spawnSync("python3", [script, ...args.slice(1)], {
    stdio: "inherit",
    shell: false,
  });
  if (result.error) console.error(JSON.stringify({status: "ERROR", code: "IO_ERROR", message: "Cannot run Python 3"}));
  process.exit(result.status ?? 4);
}
if (args[0] === "init") args = args.slice(1);
if (args[0] === "--version" || args[0] === "-v") {
  const manifest = fileURLToPath(new URL("../../package.json", import.meta.url));
  console.log(`sdlc-kit ${JSON.parse(readFileSync(manifest, "utf8")).version}`);
} else if (args[0] === "--help" || args[0] === "-h") {
  console.log("Usage: sdlc-kit [init] [--project <existing-directory>]\nSets up the current project by default without overwriting files.\nRequires Python 3.10+. Validator additionally requires PyYAML.\n\nUsage: sdlc-kit context save|read <scope> [--project <dir>]\nSaves (summary JSON on stdin) or reads the newest session-continuity snapshot.\n\nUsage: sdlc-kit agent-rules sync|check [--project <dir>] [--force]\nGenerates or checks the managed AGENTS.md/CLAUDE.md instruction blocks.\n\nUsage: sdlc-kit code-graph choose|enable|disable|status [--project <dir>]\n       sdlc-kit code-graph sync|query|context|impact [<text>] [--project <dir>]\nOptional code knowledge graph through GitNexus (noncommercial license); off until you turn it on.\n\nUsage: sdlc-kit scope list|close|reopen|amend [<scope-or-document>] [--project <dir>]\nCloses accepted scopes and records shared-document changes, one user decision each.\n\nUsage: sdlc-kit --version\nPackage version. The version installed in a project: python3 .sdlc-kit/scripts/validate.py --version");
} else if (!(
  args.length === 0 || (args.length === 2 && args[0] === "--project")
)) {
  console.error("Usage: sdlc-kit [init] [--project <existing-directory>]");
  process.exitCode = 1;
} else {
  const script = fileURLToPath(new URL("../scripts/install.py", import.meta.url));
  const result = spawnSync("python3", [script, "--project", args[1] ?? process.cwd()], {
    stdio: "inherit",
    shell: false,
  });
  if (result.error) console.error(`Cannot run Python 3: ${result.error.message}`);
  process.exitCode = result.status ?? 1;
}
