import { spawnSync } from "node:child_process";
import { existsSync, realpathSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const packageRoot = fileURLToPath(new URL("../..", import.meta.url));
const project = process.env.npm_config_local_prefix || process.env.INIT_CWD;
const globalInstall = process.env.npm_config_global === "true" ||
  process.env.npm_config_location === "global";
const localInstall = ["install", "ci"].includes(process.env.npm_command);

if (!globalInstall && localInstall && project &&
    realpathSync(project) !== realpathSync(packageRoot)) {
  if (existsSync(resolve(project, ".sdlc-kit"))) {
    console.log("SDLC settings already exist; left unchanged. Automatic upgrades are not performed.");
  } else {
    const cli = fileURLToPath(new URL("./sdlc-kit.mjs", import.meta.url));
    const result = spawnSync(process.execPath, [cli, "--project", project], {
      stdio: "inherit",
      shell: false,
    });
    if (result.error) console.error(`SDLC setup failed: ${result.error.message}`);
    process.exitCode = result.status ?? 1;
  }
}
