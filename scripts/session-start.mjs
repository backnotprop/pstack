#!/usr/bin/env node
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PLUGIN_ROOT = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "..",
);

const isResumeOrFork = (input) =>
  input.source === "resume" || input.source === "fork";

const CLAUDE_SKIP_AGENTS = new Set([
  "pstack:poteto-agent",
  "pstack:comment-sicko",
]);

const hookSpecificEnvelope = (text) => ({
  hookSpecificOutput: {
    hookEventName: "SessionStart",
    additionalContext: text,
  },
});

const HARNESSES = {
  antigravity: {
    adapter: "docs/harness/antigravity.md",
    extraNote: null,
    skip: (input) =>
      Boolean(
        input.rootConversationId &&
          input.conversationId &&
          input.rootConversationId !== input.conversationId,
      ),
    envelope: (text) => ({
      injectSteps: [{ systemMessage: { systemMessage: text } }],
    }),
  },
  claude: {
    adapter: "docs/harness/claude-code.md",
    extraNote:
      "If the shell tool is mcp__workspace__bash, also read docs/harness/claude-cowork.md.",
    skip: (input) =>
      isResumeOrFork(input) || CLAUDE_SKIP_AGENTS.has(input.agent_type),
    envelope: hookSpecificEnvelope,
  },
  codex: {
    adapter: "docs/harness/codex.md",
    extraNote: null,
    skip: isResumeOrFork,
    envelope: hookSpecificEnvelope,
  },
};

function parseHarnessArg(argv) {
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--harness" && i + 1 < argv.length) {
      return argv[i + 1].trim().toLowerCase();
    }
    if (argv[i].startsWith("--harness=")) {
      return argv[i].slice("--harness=".length).trim().toLowerCase();
    }
  }
  return null;
}

function isDisabled(env) {
  const value = (env.PSTACK_DISABLE_SESSION_HOOK ?? "").trim().toLowerCase();
  if (value === "1" || value === "true") {
    return true;
  }
  return fs.existsSync(
    path.join(os.homedir(), ".agents", "pstack-session-hook-off"),
  );
}

async function readStdinJson() {
  if (process.stdin.isTTY) {
    return null;
  }
  process.stdin.setEncoding("utf8");
  let raw = "";
  for await (const chunk of process.stdin) {
    raw += chunk;
  }
  if (!raw.trim()) {
    return null;
  }
  try {
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === "object" && !Array.isArray(parsed)
      ? parsed
      : null;
  } catch {
    return null;
  }
}

function buildMessage(pluginRoot, config) {
  const workerPath = path.join(pluginRoot, "skills/poteto-mode/worker.md");
  const lines = [
    "pstack is active in poteto-mode.",
    `Plugin root: ${pluginRoot}`,
    "If you are a spawned worker, teammate, or workflow agent (`Read .../worker.md` or assigned slice), follow your brief and skip this note.",
    "Otherwise, this note is not a user opt-in for user-gated modes (unprompted native swarms, Ultracode workflows, or goals).",
    "Before your first tool call (reading/editing files, commands, planning, review, or agents), read under Plugin root (skip if full text is in context or disabled):",
    "1. skills/poteto-mode/SKILL.md",
    `2. ${config.adapter}`,
  ];
  if (config.extraNote) {
    lines.push(config.extraNote);
  }
  lines.push(
    `Start subagent prompts with: Read ${workerPath} before anything else.`,
  );
  return lines.join("\n");
}

function emit(payload) {
  process.stdout.write(`${JSON.stringify(payload)}\n`);
}

async function main() {
  const harnessName = parseHarnessArg(process.argv.slice(2));
  const config =
    harnessName && Object.hasOwn(HARNESSES, harnessName)
      ? HARNESSES[harnessName]
      : null;
  if (!config || isDisabled(process.env)) {
    emit({});
    return;
  }
  const input = await readStdinJson();
  if (!input || config.skip(input)) {
    emit({});
    return;
  }
  emit(config.envelope(buildMessage(PLUGIN_ROOT, config)));
}

await main();
