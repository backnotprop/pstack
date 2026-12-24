# xAI: Grok Build

Read [the blueprint](./README.md) first for the words and the basis labels.

Checked on 2026-12-23 with Grok Build 2.0.21 (`public 1.0.112`) in a throwaway home directory, building on earlier 2026-12-22 and 2026-12-12 checks on Grok Build 1.0.106, `grok-build-recon` (`1.0.112` embedded docs and `2.0.6` unified bundle), and [xai-org/grok-build](https://github.com/xai-org/grok-build) at commit `2bdd1d6`. Validation, cross-harness collision probes (including plugin `rules/` and global `~/.grok/rules/` checks), and live `SessionStart` execution against a local `/v1/responses` capture stub ran (ran). No signed-in live model turn was run (untested). pstack ships both `.grok-plugin/marketplace.json` and the adapter [`docs/harness/grok-build.md`](../harness/grok-build.md). This page holds the probes, the marketplace file, the hook and rules findings, and what remains open.

## Names

| Thing | Name | Basis |
| --- | --- | --- |
| Provider | The repositories say both xAI and SpaceXAI. The GitHub organization is `xai-org`. | docs |
| Harness | Grok Build. The binary is `grok`. The npm package is `@xai-official/grok`. | docs, ran |
| In the `skills` CLI | "Grok Build", `--agent grok`. | docs |

Grok Build's guide says "vendor" for another provider, and "vendor surface" for one of its component types, such as its skills or its rules. It says "harness" the way these pages do.

## Surfaces

| Surface | How | Basis |
| --- | --- | --- |
| The `grok` terminal app | `grok` | docs |
| Headless runs | `grok -p "<prompt>"` | docs |
| Editors | Through the Agent Client Protocol. | docs |

## What the first probe showed

The probe ran before this repository had a file for Grok Build.

| Step | Result | Basis |
| --- | --- | --- |
| `grok plugin validate` on this repository | Valid: `pstack`, `0.15.51`, one skills folder, one agents folder. | ran |
| `grok plugin install netbrah/pstack --trust` | Installed from GitHub. | ran |
| `grok inspect --json` after that install | 60 skills from the plugin, and two subagents, `pstack:poteto-agent` and `pstack:comment-sicko`. | ran |
| `grok plugin marketplace add` on this repository | Refused with "No installable plugins found". The log says that the entry's source path is empty. | ran |
| The same with other spellings of the root: `.`, `./.`, and `{"type": "local", "path": "./"}` | Refused in the same way. | ran |
| The same on a copy with manifests and no marketplace file | Refused. A `.grok-plugin/plugin.json` beside the Claude marketplace file changed nothing either. | ran |
| The same with a URL source in a scratch marketplace | Added, and `grok plugin install pstack --trust` installed. | ran |
| The same with a copy of the plugin in a subfolder, and the entry's source set to that folder | Added and installed, with the same 60 skills and two subagents. | ran |
| `npx skills add ... --agent grok` | Wrote `.grok/skills/<name>/`. In a folder that Grok Build does not trust yet, `grok inspect` listed no project skills. | ran |

So pstack installed in Grok Build with one command and no change to this repository. Only the marketplace route failed. [The marketplace file](#the-marketplace-file) fixed that.

An install lands in `~/.grok/installed-plugins/pstack-<hash>/` and holds the whole repository, `docs/` included (ran). Grok Build listed a marketplace from a local folder under the folder's name, not under the `name` in the file (ran).

## The marketplace file

[`.grok-plugin/marketplace.json`](../../.grok-plugin/marketplace.json) names the marketplace `pstack` and lists one plugin, `pstack`. Its entry points to this repository by URL, because Grok Build rejects a plugin at the marketplace root. [Packaging](./packaging.md#one-marketplace-file-for-each-harness) has the tests and the costs of that source.

| Step | Result | Basis |
| --- | --- | --- |
| `grok plugin marketplace add netbrah/pstack --git-ref <branch>`, on the branch that adds the file | Added, with one plugin. The same command was refused before the file existed. | ran |
| `grok plugin install pstack --trust` after that | Installed 60 skills and both subagents. The plugin came from the default branch, not from `<branch>`. | ran |
| `grok plugin install netbrah/pstack@<branch> --trust` | Installed the branch itself, with no marketplace. | ran |

The entry uses field names from xAI's official marketplace: `name`, `description`, `category`, `source`, and `homepage` (docs). Its category is `development`, the one that marketplace uses most (docs). The entry pins no commit, because a file cannot name the commit that holds it.

## What Grok Build reads and loads

| Part of pstack | What Grok Build does with it | Basis |
| --- | --- | --- |
| Root `plugin.json` | Reads it as the manifest. Without it, Grok Build falls back to `.grok-plugin/plugin.json`, `.claude-plugin/plugin.json`, then `.cursor-plugin/plugin.json`. | ran |
| `.grok-plugin/marketplace.json` | Reads it as the marketplace `pstack`. | ran |
| `.claude-plugin/marketplace.json` | Skips it, because its own file comes first. Before that file existed, Grok Build read this one and rejected the entry, because the source is `./`. | docs, ran |
| `skills/` | Loads all 60. A plugin skill shows as `/<name>`, and as `/pstack:<name>` when the name is ambiguous. | ran, docs |
| `agents/` | Registers both subagents as `pstack:<name>`. Omitting `tools:` and `model:` in `agents/*.md` inherits the full core toolset (`grok_build_core_toolset(true)`) and the parent model. | ran, source |
| `rules/` inside a plugin | Ignored completely. Grok Build plugins support `skills/`, `commands/`, `agents/`, `hooks/hooks.json`, `.mcp.json`, and `.lsp.json` only. A scratch plugin with `rules/probe.md` loaded zero plugin rules in `grok inspect --json`, while `agy plugin validate` counted `rules: 1`. pstack forbids top-level `rules/` to prevent Antigravity leaks. | ran, docs |
| `disable-model-invocation` in `SKILL.md` | Honors it, so Grok Build needs no second file as Codex does. | docs |
| `hooks/hooks.json`, `.mcp.json`, `commands/` | Grok Build loads `hooks/hooks.json` in Claude Code's nested matcher-group format (accepting `sessionStart` as an alias and rejecting Cursor's flat array format at runtime). pstack omits `hooks/hooks.json`, `.mcp.json`, and `commands/`. | ran, docs |
| `.antigravity-plugin/plugin.json`, root `hooks.json`, `hooks/claude-hooks.json`, `hooks/codex-hooks.json`, `extensions.com.openai` in root `plugin.json` | Ignores them cleanly. `grok plugin validate` exits 0 with zero warnings, and `grok inspect --json` loads 60 skills and both subagents. | ran |

A plugin stays off until the user installs and enables it. Its skills, hooks, and MCP servers stay inactive until the user trusts it, which `--trust` does at install (docs, ran).

## Why pstack ships no Grok Build SessionStart hook

Grok Build loads and runs plugin `SessionStart` hooks from `hooks/hooks.json`, but `SessionStart` cannot inject context into the model prompt (docs, ran).

- `docs.x.ai/build/features/hooks.md` and the `1.0.112` embedded `10-hooks.md` guide classify `SessionStart` as a passive, observe-only event whose stdout only reads a top-level `systemMessage` and adds nothing to the model prompt (docs).
- The unpacked `2.0.6` unified `agent-host` bundle confirms `SessionStartRequestResponse({})` carries no `additionalContext` field in `agent-exec/dist/hook-executor.js` and `redacted-protos/dist/generated/agent/v1/hooks_redacted.js` (binary).
- A live capture probe on Grok Build 2.0.21 against an ephemeral local `/v1/responses` stub confirmed that `SessionStart` fired asynchronously (finishing 39 ms after `/v1/responses` was already sent), and none of `hookSpecificOutput.additionalContext`, `additionalContext`, `additional_context`, `systemMessage`, `context`, or plain-text stdout appeared in the `/v1/responses` payload (ran).
- `UserPromptSubmit` cannot inject model context either (docs).
- Two runtime behaviors are worth keeping in mind if Grok Build adds context injection later. `grok` sends `"source": "new"` rather than `"startup"`, so `"matcher": "startup"` never fires, and `grok plugin validate` checks only whether `hooks/hooks.json` exists rather than validating its JSON syntax or schema (ran).

Because Grok Build ignores `SessionStart` stdout and `hooks/hooks.json` collides with Cursor, pstack ships no Grok Build hook and omits `hooks/hooks.json`.

## It also reads other harnesses' folders

Grok Build picks up files that Claude Code and Cursor own, unless the user turns that off under `[compat.claude]` or `[compat.cursor]` (docs). `grok inspect` listed both sets of switches as on by default (ran). A third table, `[compat.codex]`, is reserved. Grok Build does not read `.codex` folders (docs).

| Kind | Folders it reads | Basis |
| --- | --- | --- |
| Skills | `.grok/skills/`, `.agents/skills/`, `.claude/skills/`, `.cursor/skills/`, and the same under the home directory. | docs |
| Rules | `AGENTS.md`, `CLAUDE.md`, and `*.md` in `.grok/rules/`, `.claude/rules/`, and `.cursor/rules/`. | docs |
| MCP servers | `~/.claude.json`, `.cursor/mcp.json`, and `.mcp.json`. | docs |
| Hooks | `.claude/settings.json` and `.cursor/hooks.json`. | docs |

So a machine that has pstack's skills for Claude Code or Cursor can show them in Grok Build with no install. Grok Build keeps one skill for each name. A skill from one of those folders wins over a plugin skill of the same name, and the plugin's copy stays reachable as `/pstack:<name>` (docs).

## Runtime and workflow findings

[`docs/harness/grok-build.md`](../harness/grok-build.md) holds the full adapter. Key verified findings behind it:

- Five tools expose display names that differ from their internal IDs: `run_terminal_cmd` (`run_terminal_command`), `task` (`spawn_subagent`), `get_task_output` (`get_command_or_subagent_output`), `wait_tasks` (`wait_commands_or_subagents`), and `kill_task` (`kill_command_or_subagent`) (docs, source).
- `TaskToolInput` in `crates/common/xai-tool-types/src/task.rs` accepts `prompt`, `description`, optional `subagent_type` (plugin, project, and user agents only; omitted defaults to `general-purpose`), `run_in_background` (default `true`), `isolation` (`none` or `worktree`, mutually exclusive with `cwd`), `resume_from`, `cwd`, and `model` (no separate `reasoning_effort` argument; `capability_mode` is host-internal and ignored) (source).
- `agents/poteto-agent.md` and `agents/comment-sicko.md` omit `tools:` and `model:`. In `crates/codegen/xai-grok-agent/src/config.rs`, empty `tools` means inherit all (`grok_build_core_toolset(true)`) and omitted `model` inherits the parent model (source).
- Nesting depth (`subagents.max_depth`) defaults to `1` on the shell route and `5` on the daemon route (docs).
- Workflows split by route. The shell route runs Rhai scripts (`.grok/workflows/*.rhai`, `~/.grok/workflows/*.rhai`) through the `workflow` tool (`agent()`, `parallel()`, `budget()`, `agent_budget`, per-child `effort`). The unified daemon route runs sandboxed Deno JavaScript modules (`.grok/workflows/*.js`, `~/.grok/workflows/*.js`) through background `Execute` cells using `host.agent`, `Promise.all`, `host.run`, and `host.mcp`, automatically converting `.rhai` scripts to sibling `.js` files (docs, binary).
- Global rules in `~/.grok/rules/*.md` load automatically in every project as plain Markdown with no frontmatter required. An isolated-HOME probe on Grok Build 2.0.21 confirmed `~/.grok/rules/pstack-models.md` loaded in `grok inspect --json` as `scope: "global"`, `fileType: "rules"` (ran). Under `workspace`, `read-only`, and `strict` sandbox profiles, file tools refuse writes to `~/.grok/rules/` (docs).

## Done

- [`.grok-plugin/marketplace.json`](../../.grok-plugin/marketplace.json), so that Grok Build accepts this repository as a marketplace.
- [`docs/harness/grok-build.md`](../harness/grok-build.md), mapping tools, rules, `SessionStart` hook status, Rhai and JS workflows, subagents, models, `setup-pstack`, paths, and Cursor-only deltas.
- Harness section pointers, `setup-pstack` global rule wiring (`~/.grok/rules/pstack-models.md` with `~/.agents/pstack-models.md` fallback and a guard so Grok Build never replaces native `grok-*` slugs), multi-agent skill updates (`swarm`, `arena`), and `README.md` install instructions.
- Verified `agents/poteto-agent.md` tool and model inheritance from source, plugin `rules/` non-support on `grok 2.0.21`, and Antigravity `rules/` collision guard in `mirror-assets/packaging-check.py`.

## Open

1. **Run a signed-in live model turn.** Needs a login to verify `pstack:poteto-agent` spawn and workflow execution end to end.
2. **Consider a `plugin-index.json`.** Beside the marketplace file, it lets Grok Build's marketplace browser show a plugin's skills and subagents before an install (docs). xAI's official marketplace has one (docs).

## Sources

| Source | Used for | Opened |
| --- | --- | --- |
| [xai-org/grok-build](https://github.com/xai-org/grok-build) | The harness, with public source. The guide was read, and a few tool files under `crates/codegen/xai-grok-tools/src/implementations/`. The guide is in `crates/codegen/xai-grok-pager/docs/`: `user-guide/08-skills.md`, `09-plugins.md`, `12-project-rules.md`, `14-headless-mode.md`, `16-subagents.md`, `17-sessions.md`, `05-configuration.md`, and `tutorial/01-coming-from-another-tool.md`. | Yes, at `2bdd1d6`. |
| [xai-org/plugin-marketplace](https://github.com/xai-org/plugin-marketplace) | xAI's official marketplace: its layout and its catalog format. | Yes, at `8020539`. |
| [`@xai-official/grok` on npm](https://www.npmjs.com/package/@xai-official/grok) | The CLI that ran the probes (`1.0.106` and `2.0.21`, `public 1.0.112`). | Yes, ran on 2026-12-12, 2026-12-22, and 2026-12-23. |
| Grok Build `1.0.112` embedded docs and `2.0.6` unified bundle (`grok-build-recon`) | Daemon-route JS workflows, Rhai workflow migration, `10-hooks.md` passive `SessionStart`, `12-project-rules.md`, `16-subagents.md`, and `SessionStartRequestResponse` proto shape. | Yes, on 2026-12-23. |
| Grok Build docs snapshot (`docs.x.ai/build/features/hooks.md`, `skills-plugins-marketplaces.md`) | Passive `SessionStart` semantics, plugin hooks discovery, `--trust` behavior. | Yes, local snapshot on 2026-12-22. |
| [vercel-labs/skills, `docs/agents.md`](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) | The `--agent grok` folders. | Yes, at `d6a9216`. |
| [xai-org/grok-build-plugin-cc](https://github.com/xai-org/grok-build-plugin-cc) | A Claude Code plugin that hands work to Grok Build. | No. Listed in the organization. |
| [x.ai/cli](https://x.ai/cli) | The product page. | No. The `grok-build` README names it. |
