#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const args = process.argv.slice(2);
if (args.length === 0 || args[0] === "--help" || args[0] === "-h") {
  console.log("Usage: sdlc-kit init [--project <existing-directory>]\nInstalls .sdlc-kit and native entry points without overwriting files.\nRequires Python 3.10+. Validator additionally requires PyYAML.");
} else if (args[0] !== "init" || !(
  args.length === 1 || (args.length === 3 && args[1] === "--project")
)) {
  console.error("Usage: sdlc-kit init [--project <existing-directory>]");
  process.exitCode = 1;
} else {
  const script = fileURLToPath(new URL("../sdlc/scripts/install.py", import.meta.url));
  const result = spawnSync("python3", [script, "--project", args[2] ?? process.cwd()], {
    stdio: "inherit",
    shell: false,
  });
  if (result.error) console.error(`Cannot run Python 3: ${result.error.message}`);
  process.exitCode = result.status ?? 1;
}
