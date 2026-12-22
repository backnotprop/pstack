import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const REPO_ROOT = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "..",
);
const SCRIPT = path.join(REPO_ROOT, "scripts/session-start.mjs");
const DEFAULT_HOME = fs.mkdtempSync(
  path.join(os.tmpdir(), "pstack-hook-test-home-"),
);

test.after(() => {
  fs.rmSync(DEFAULT_HOME, { recursive: true, force: true });
});

function runHook({
  script = SCRIPT,
  args = [],
  stdin = "",
  env = {},
  cwd = os.tmpdir(),
} = {}) {
  const cleanEnv = { PATH: process.env.PATH, HOME: DEFAULT_HOME };
  for (const [k, v] of Object.entries(env)) {
    if (v !== undefined) {
      cleanEnv[k] = v;
    }
  }
  const result = spawnSync(process.execPath, [script, ...args], {
    input: stdin,
    encoding: "utf8",
    cwd,
    env: cleanEnv,
  });
  assert.equal(result.error, undefined);
  assert.equal(result.status, 0, `stderr: ${result.stderr}`);
  assert.equal(result.stderr, "");
  assert.ok(result.stdout.endsWith("\n"), "stdout must end with a newline");
  const lines = result.stdout.slice(0, -1).split("\n");
  assert.equal(lines.length, 1, "stdout must be single-line JSON");
  return JSON.parse(lines[0]);
}

function extractMessage(harness, payload) {
  if (harness === "antigravity") {
    assert.deepEqual(Object.keys(payload), ["injectSteps"]);
    assert.equal(payload.injectSteps.length, 1);
    assert.deepEqual(Object.keys(payload.injectSteps[0]), ["systemMessage"]);
    assert.deepEqual(Object.keys(payload.injectSteps[0].systemMessage), [
      "systemMessage",
    ]);
    return payload.injectSteps[0].systemMessage.systemMessage;
  }
  assert.deepEqual(Object.keys(payload), ["hookSpecificOutput"]);
  assert.deepEqual(Object.keys(payload.hookSpecificOutput).sort(), [
    "additionalContext",
    "hookEventName",
  ]);
  assert.equal(payload.hookSpecificOutput.hookEventName, "SessionStart");
  return payload.hookSpecificOutput.additionalContext;
}

function assertPayloadContent(text, pluginRoot, relativePaths) {
  assert.equal(typeof text, "string");
  assert.ok(text.length < 1000, `expected <1000 chars, got ${text.length}`);
  assert.ok(text.includes(`Plugin root: ${pluginRoot}`));
  assert.ok(
    text.includes(
      "Otherwise, stay single-agent on casual prompts and follow the adapter before spawning agents, workflows, or swarms.",
    ),
  );
  assert.ok(!text.includes("not a user opt-in"));
  const workerAbs = path.join(pluginRoot, "skills/poteto-mode/worker.md");
  assert.ok(
    text.includes(
      `Start subagent prompts with: Read ${workerAbs} before anything else.`,
    ),
  );
  for (const rel of relativePaths) {
    const repoAbs = path.join(REPO_ROOT, rel);
    assert.ok(fs.existsSync(repoAbs), `expected repo file to exist: ${repoAbs}`);
    assert.ok(text.includes(rel), `expected output to reference ${rel}`);
  }
}

for (const input of [
  {
    hookEventName: "SessionStart",
    conversationId: "conv-root",
    rootConversationId: "conv-root",
  },
  {
    hookEventName: "SessionStart",
    conversationId: "conv-only",
  },
  {
    hookEventName: "SessionStart",
  },
]) {
  test(`antigravity root session (${Object.keys(input).join(",")}) emits strict camelCase injectSteps payload`, () => {
    const payload = runHook({
      args: ["--harness", "antigravity"],
      stdin: JSON.stringify(input),
    });
    const text = extractMessage("antigravity", payload);
    assertPayloadContent(text, REPO_ROOT, [
      "skills/poteto-mode/SKILL.md",
      "docs/harness/antigravity.md",
      "skills/poteto-mode/worker.md",
    ]);
    assert.ok(!text.includes("claude-cowork.md"));
  });
}

test("antigravity subagent session returns empty object", () => {
  const payload = runHook({
    args: ["--harness", "antigravity"],
    stdin: JSON.stringify({
      hookEventName: "SessionStart",
      conversationId: "conv-child",
      rootConversationId: "conv-root",
    }),
  });
  assert.deepEqual(payload, {});
});

for (const source of ["startup", "clear", "compact"]) {
  test(`claude ${source} emits strict hookSpecificOutput with cowork note`, () => {
    const payload = runHook({
      args: ["--harness", "claude"],
      stdin: JSON.stringify({
        hook_event_name: "SessionStart",
        source,
      }),
    });
    const text = extractMessage("claude", payload);
    assertPayloadContent(text, REPO_ROOT, [
      "skills/poteto-mode/SKILL.md",
      "docs/harness/claude-code.md",
      "docs/harness/claude-cowork.md",
      "skills/poteto-mode/worker.md",
    ]);
    assert.ok(text.includes("mcp__workspace__bash"));
  });
}

for (const source of ["resume", "fork"]) {
  test(`claude ${source} returns empty object`, () => {
    const payload = runHook({
      args: ["--harness", "claude"],
      stdin: JSON.stringify({
        hook_event_name: "SessionStart",
        source,
      }),
    });
    assert.deepEqual(payload, {});
  });
}

for (const agentType of ["pstack:poteto-agent", "pstack:comment-sicko"]) {
  test(`claude skips ${agentType} subagent sessions`, () => {
    const payload = runHook({
      args: ["--harness", "claude"],
      stdin: JSON.stringify({
        hook_event_name: "SessionStart",
        source: "startup",
        agent_type: agentType,
      }),
    });
    assert.deepEqual(payload, {});
  });
}

for (const source of ["startup", "clear", "compact"]) {
  test(`codex ${source} emits strict hookSpecificOutput without cowork note`, () => {
    const payload = runHook({
      args: ["--harness", "codex"],
      stdin: JSON.stringify({
        hook_event_name: "SessionStart",
        source,
      }),
    });
    const text = extractMessage("codex", payload);
    assertPayloadContent(text, REPO_ROOT, [
      "skills/poteto-mode/SKILL.md",
      "docs/harness/codex.md",
      "skills/poteto-mode/worker.md",
    ]);
    assert.ok(!text.includes("claude-cowork.md"));
  });
}

for (const source of ["resume", "fork"]) {
  test(`codex ${source} returns empty object`, () => {
    const payload = runHook({
      args: ["--harness", "codex"],
      stdin: JSON.stringify({
        hook_event_name: "SessionStart",
        source,
      }),
    });
    assert.deepEqual(payload, {});
  });
}

for (const harness of ["antigravity", "claude", "codex"]) {
  for (const flag of ["1", "true", " TRUE "]) {
    test(`PSTACK_DISABLE_SESSION_HOOK=${JSON.stringify(flag)} disables ${harness}`, () => {
      const payload = runHook({
        args: ["--harness", harness],
        stdin: JSON.stringify({ source: "startup" }),
        env: { PSTACK_DISABLE_SESSION_HOOK: flag },
      });
      assert.deepEqual(payload, {});
    });
  }

  for (const flag of ["0", "false", " FALSE "]) {
    test(`PSTACK_DISABLE_SESSION_HOOK=${JSON.stringify(flag)} keeps ${harness} active`, () => {
      const payload = runHook({
        args: ["--harness", harness],
        stdin: JSON.stringify({ source: "startup" }),
        env: { PSTACK_DISABLE_SESSION_HOOK: flag },
      });
      const text = extractMessage(harness, payload);
      assert.ok(text.includes("poteto-mode"));
    });
  }
}

test("sentinel file ~/.agents/pstack-session-hook-off disables all harnesses", () => {
  const tempHome = fs.mkdtempSync(
    path.join(os.tmpdir(), "pstack-hook-sentinel-"),
  );
  try {
    const agentsDir = path.join(tempHome, ".agents");
    fs.mkdirSync(agentsDir, { recursive: true });
    fs.writeFileSync(path.join(agentsDir, "pstack-session-hook-off"), "");
    for (const harness of ["antigravity", "claude", "codex"]) {
      const payload = runHook({
        args: ["--harness", harness],
        stdin: JSON.stringify({ source: "startup" }),
        env: { HOME: tempHome },
      });
      assert.deepEqual(payload, {});
    }
  } finally {
    fs.rmSync(tempHome, { recursive: true, force: true });
  }
});

test("empty, whitespace, malformed, and non-object stdin fail open to empty object", () => {
  for (const harness of ["antigravity", "claude", "codex"]) {
    for (const stdin of ["", "   \n", "{not-json", "[]", "null", "\"str\""]) {
      const payload = runHook({ args: ["--harness", harness], stdin });
      assert.deepEqual(payload, {});
    }
  }
});

test("missing or unknown --harness fails open to empty object", () => {
  const misleadingEnv = {
    CODEX_HOME: "/tmp/codex",
    CLAUDE_CODE_SESSION_ID: "sess-1",
  };
  const misleadingStdin = JSON.stringify({
    hookEventName: "SessionStart",
    hook_event_name: "SessionStart",
    conversationId: "conv-1",
    source: "startup",
  });
  for (const args of [
    [],
    ["--harness"],
    ["--harness="],
    ["--harness", "cursor"],
    ["--harness=toString"],
  ]) {
    const payload = runHook({
      args,
      stdin: misleadingStdin,
      env: misleadingEnv,
    });
    assert.deepEqual(payload, {});
  }
});

test("staged script under >=130-char spaced path stays under 1000 chars for all harnesses", () => {
  const baseDir = fs.realpathSync(
    fs.mkdtempSync(path.join(os.tmpdir(), "pstack long ")),
  );
  try {
    let stagedRoot = path.join(
      baseDir,
      "plugin cache with spaces",
      "pstack",
      "0.15.51+mirror.2",
    );
    if (stagedRoot.length < 130) {
      const pad = "x".repeat(Math.max(1, 130 - stagedRoot.length - 1));
      stagedRoot = path.join(stagedRoot, pad);
    }
    assert.ok(stagedRoot.length >= 130);
    assert.ok(stagedRoot.includes(" "));
    const stagedScriptDir = path.join(stagedRoot, "scripts");
    fs.mkdirSync(stagedScriptDir, { recursive: true });
    const stagedScript = path.join(stagedScriptDir, "session-start.mjs");
    fs.copyFileSync(SCRIPT, stagedScript);
    fs.chmodSync(stagedScript, 0o755);

    const adapters = {
      antigravity: ["skills/poteto-mode/SKILL.md", "docs/harness/antigravity.md", "skills/poteto-mode/worker.md"],
      claude: ["skills/poteto-mode/SKILL.md", "docs/harness/claude-code.md", "docs/harness/claude-cowork.md", "skills/poteto-mode/worker.md"],
      codex: ["skills/poteto-mode/SKILL.md", "docs/harness/codex.md", "skills/poteto-mode/worker.md"],
    };

    for (const [harness, expectedPaths] of Object.entries(adapters)) {
      const payload = runHook({
        script: stagedScript,
        args: [`--harness=${harness}`],
        stdin: JSON.stringify({ source: "startup" }),
      });
      const text = extractMessage(harness, payload);
      assertPayloadContent(text, stagedRoot, expectedPaths);
    }
  } finally {
    fs.rmSync(baseDir, { recursive: true, force: true });
  }
});
