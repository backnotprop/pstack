import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PLUGIN_ROOT = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "..",
);

function isDisabled(env: NodeJS.ProcessEnv): boolean {
  const value = (env.PSTACK_DISABLE_SESSION_HOOK ?? "").trim().toLowerCase();
  if (value === "1" || value === "true") {
    return true;
  }
  return fs.existsSync(
    path.join(os.homedir(), ".agents", "pstack-session-hook-off"),
  );
}

function buildMessage(pluginRoot: string): string {
  const workerPath = path.join(pluginRoot, "skills/poteto-mode/worker.md");
  return [
    "pstack is active in poteto-mode.",
    `Plugin root: ${pluginRoot}`,
    "If you are a spawned worker, teammate, or workflow agent (`Read .../worker.md` or assigned slice), follow your brief and skip this note.",
    "Otherwise, stay single-agent on casual prompts and follow the adapter before spawning agents, workflows, or swarms.",
    "Before your first tool call (reading/editing files, commands, planning, review, or agents), read under Plugin root (skip if full text is in context or disabled):",
    "1. skills/poteto-mode/SKILL.md",
    "2. docs/harness/omp.md",
    `Start subagent prompts with: Read ${workerPath} before anything else.`,
  ].join("\n");
}

export default function pstackSessionStart(pi: {
  on: (event: string, handler: (...args: unknown[]) => unknown) => void;
}): void {
  let injected = false;

  pi.on("session_clear", () => {
    injected = false;
  });

  pi.on("session_switch", () => {
    injected = false;
  });

  pi.on("before_agent_start", () => {
    if (injected || isDisabled(process.env)) {
      return;
    }
    injected = true;
    return {
      message: {
        customType: "pstack-poteto-mode",
        content: buildMessage(PLUGIN_ROOT),
        display: false,
      },
    };
  });
}
