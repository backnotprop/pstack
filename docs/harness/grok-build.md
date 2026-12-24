# pstack in Grok Build

pstack skills use Cursor names. This reference covers xAI Grok Build across the `grok` terminal app, headless `grok -p`, and ACP editors. Read this file once per session, then map each Cursor name in a skill with the tables below. `<pstack>` means the folder that holds `skills/` and `docs/`. If a Cursor field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

Install pstack as a plugin or as standalone skills.

- Plugin install. Run `grok plugin marketplace add netbrah/pstack`, then `grok plugin install pstack --trust`. You can also install directly without a marketplace via `grok plugin install netbrah/pstack --trust`, or install a branch via `grok plugin install netbrah/pstack@<branch> --trust`. To update, run `grok plugin update pstack`. Grok Build reads root `plugin.json`, copies the full repository including `docs/` under `~/.grok/installed-plugins/`, honors `disable-model-invocation: true` natively (15 model-invocable skills and 45 explicit-only skills), and registers both bundled subagents (`pstack:poteto-agent` and `pstack:comment-sicko`). Without `--trust`, `grok plugin install` warns and refuses to install. Type a plugin skill as `/<name>`, or `/pstack:<name>` when a local, user, or compat skill has the same name.
- Standalone skill install. Run `npx skills add netbrah/pstack --agent grok` to install skills into `.grok/skills/`, or into `~/.grok/skills/` with `-g`. Grok Build also scans `.agents/skills/` and `~/.agents/skills/`. This install has no `docs/` folder and no `agents/` folder. Project skills in `.grok/skills/` load after you trust the folder (`--trust` or an interactive grant).

## SessionStart hook and activation

pstack ships no Grok Build `SessionStart` hook and omits `hooks/hooks.json`.

- Passive `SessionStart`. Grok Build loads plugin hooks from `hooks/hooks.json` in Claude Code's nested matcher-group format, but `SessionStart` is a passive event whose stdout is never added to the model prompt. On Grok Build 2.0.21, `SessionStart` fires asynchronously after `/v1/responses` is sent, and `hookSpecificOutput.additionalContext`, `additionalContext`, `systemMessage`, and plain stdout do not reach the model. `UserPromptSubmit` can block a prompt, but cannot inject model context either.
- Cross-harness safety. `hooks/hooks.json` collides across Cursor, Grok Build, Claude Code, and Antigravity, so this mirror keeps it absent.
- Activation. Run `/poteto-mode` (or `/pstack:poteto-mode`) to enter poteto-mode for a session. For always-on activation across projects, add your own Markdown note under `~/.grok/rules/`. Do not put a rule file inside a plugin, because Grok Build ignores `rules/` inside plugins.

## Rules

Grok Build loads plain Markdown rules into context automatically.

- Home rules load in every project regardless of folder trust, in this order. First `$GROK_HOME/rules/*.md` (default `~/.grok/rules/*.md`), then `~/.claude/rules/*.md` when `compat.claude.rules` is enabled (default on), then `~/.cursor/rules/*.md` and `*.mdc` when `compat.cursor.rules` is enabled (default on), then each directory in `[paths] extra_rule_dirs` in `~/.grok/config.toml`.
- Project rules require folder trust and load from the git repository root down to the current working directory, with deeper files taking precedence and `.gitignore` respected. Grok Build reads `Agents.md`, `Claude.md`, `CLAUDE.md`, `CLAUDE.local.md`, `AGENT.md`, and `AGENTS.md`, plus `*.md` inside `.grok/rules/`, `.claude/rules/` (compat), and `.cursor/rules/` (compat, including `.cursorrules` and `.mdc`).
- Frontmatter. Every `*.md` file in `.grok/rules/` or `~/.grok/rules/` loads in full with no frontmatter needed. Only `*.mdc` files directly in `.cursor/rules/` or `~/.cursor/rules/` filter on `alwaysApply`, `globs`, or `description`.
- Plugin rules. Grok Build plugins support `skills/`, `commands/`, `agents/`, `hooks/hooks.json`, `.mcp.json`, and `.lsp.json`. Plugins do not load `rules/`.
- Sandbox writes. Under the `workspace`, `read-only`, and `strict` sandbox profiles, the agent's tools cannot create or edit files in `~/.grok/rules/`. Edit those files outside the sandboxed session.

## Tools

Five built-in tools have display names that differ from their internal IDs. Use the name your session's tool list exposes.

| Cursor | Grok Build |
| --- | --- |
| `Task` | `spawn_subagent` (internal ID `task`). Collect background results with `get_command_or_subagent_output` (`get_task_output`) or `wait_commands_or_subagents` (`wait_tasks`), and stop with `kill_command_or_subagent` (`kill_task`). On the daemon route, `get_task_output` and `wait_tasks` are absent and finished subagents wake the parent automatically. For scripted fan-out or pipelines, see Workflows and multi-agent playbooks. |
| `AskQuestion` | `ask_user_question`. Absent in headless `grok -p` mode, so ask in plain text or follow autonomous-run rules. |
| Open a todolist, or copy steps into the todolist tool | `todo_write` when the session offers it. Otherwise keep the checklist in your reply and update it at each phase. |
| Run another pstack skill (`/name` or "the **name** skill") | `read_file` on `<pstack>/skills/<name>/SKILL.md` and follow it. When you ask the user to type a skill, write `/<name>`, or `/pstack:<name>` if a local or compat skill shadows that name. |
| `/loop` | Native `/loop [interval] <prompt>` (minimum `60s`), or `scheduler_create`, `scheduler_list`, and `scheduler_delete` on the shell route, and `monitor` for streaming shell events. Each scheduled fire runs in a detached subagent that cannot see conversation history, so every stored prompt must stand alone. |
| `control-cli` | `run_terminal_command` (internal ID `run_terminal_cmd`, or `Shell` in the Cursor preset). Pass `block_until_ms: 0` for background commands, and use tmux or a PTY for interactive TUIs. |
| `control-ui` | No built-in browser tool. Use Playwright, CDP, or a configured browser MCP server. |
| `create-skill` | Built-in `/create-skill` command, or follow the Agent Skills format at agentskills.io. |
| `Grep`, `Glob` | `grep` (or `hashline_grep`), `list_dir`, `read_file` (or `hashline_read`), `search_replace` (or `hashline_edit`), or `run_terminal_command` with `rg`. |
| MCP tools | `search_tool` and `use_tool` with qualified `server__tool` keys (or `host.mcp` inside daemon-route JS workflows and `Execute` cells). |

## Subagent fields

| Cursor | Grok Build |
| --- | --- |
| `subagent_type: generalPurpose` | Omit `subagent_type`. Built-in types (`general-purpose`, `explore`, `plan`) cannot be picked by name, and omitting `subagent_type` runs `general-purpose` with full read, write, and shell access. |
| `poteto-agent` | On a plugin install, pass `subagent_type: "pstack:poteto-agent"`. Because `agents/poteto-agent.md` omits `tools:` and `model:`, Grok Build gives it the full core toolset, inherited MCP servers, and the parent's model. Start `prompt` with `Read <pstack>/skills/poteto-mode/worker.md before anything else.` and include `<pstack>/skills/poteto-mode/SKILL.md`. On a standalone install, omit `subagent_type` and add `Read <pstack>/skills/poteto-mode/SKILL.md in full, including its Principles section, before any work.` |
| `comment-sicko` | On a plugin install, pass `subagent_type: "pstack:comment-sicko"`. On a standalone install, omit `subagent_type` and paste `<pstack>/skills/no-comments/references/comment-sicko.md` verbatim before the scope. |
| `readonly: true` | `spawn_subagent` has no `readonly` parameter (`capability_mode` is host-internal and ignored if sent). Tell the subagent not to edit files in `prompt` and check `git status` afterward. Inside a daemon-route JS workflow, `host.agent` accepts `readonly: true`, which also disables shell commands including `git`. |
| `readonly: false` | Omit. `general-purpose` and bundled plugin agents default to full access and inherit parent-connected MCP servers (`mcpInheritance: all`). |
| `environment: "cloud"` | `isolation: "worktree"`. Grok Build runs the child in an isolated git worktree and returns the worktree path. Do not combine `isolation: "worktree"` with `cwd`. Under the `strict`, `read-only`, and `minimal` sandbox profiles, worktree isolation falls back to the session folder (`workspace` allows worktrees), so give each writer its own directory or explicit worktree under those profiles. |
| `environment: "local"` | `isolation: "none"` or omit. |
| `cloud_base_branch: <b>` | Pass `isolation: "worktree"` and tell the subagent to check out `<b>` first. |
| `run_in_background: true` | `run_in_background: true` (already the default). |
| `resume` | Keep fresh subagents as the default per poteto-mode. When a finished child in this session must continue with its transcript and state, pass `resume_from: "<subagent-id>"` and omit `model` and `cwd`. `send_subagent_message` is off by default (`[features] active_agent_messages`). |
| `file_attachments` | List the file paths in `prompt`. |

Nesting depth depends on the route. On the shell route, `subagents.max_depth` defaults to `1`, so only the top-level session receives `spawn_subagent`. On the daemon route, `subagents.max_depth` defaults to `5` (top-level plus four child levels). Change it with `[subagents] max_depth` in `~/.grok/config.toml` or `GROK_SUBAGENTS_MAX_DEPTH`.

## Workflows and multi-agent playbooks

Grok Build has two workflow engines, chosen by the active route. Check your session's tool list to see which route is active.

1. **Shell route (Rhai workflows, `.rhai`).** Saved workflows live in `.grok/workflows/*.rhai` (project, requires folder trust) and `~/.grok/workflows/*.rhai` (user). The model invokes them through the `workflow` tool with `source.type` set to `name`, `script` (inline Rhai starting with `let meta = #{ name: ..., description: ... };`), `script_path`, `resume`, `pause`, or `stop`. Scripts use `agent()` and `parallel()` under an `agent_budget` cap (default 128, up to 1,024; concurrency default 32), `budget()`, per-child `effort`, and `validate_only` smoke checks. Users run saved scripts with `/workflow <name>` or `/<name>`.
2. **Daemon route (JavaScript module workflows, `.js`, and `Execute` cells).** On the unified daemon route (`grok 2.0.x`), workflows are sandboxed Deno JavaScript modules in `.grok/workflows/*.js` and `~/.grok/workflows/*.js`. Each file starts with a JSDoc front-matter comment (`/**` on line 1, `name`, `description`, optional `when_to_use` and `phase: <title> -- <detail>` lines between `---` fences) and exports `export default async function(args)`. The model has no `workflow` tool on this route and runs workflows or ad-hoc orchestration in a background `Execute` cell through the `host` global (`host.agent(prompt, { label, readonly, schema, model, modelParameters }).wait()`, `Promise.all(...)` for parallel fan-out, `host.run(...)` for shell commands, and `host.mcp` for MCP tools). `.rhai` files do not run directly on the daemon route; running one triggers automatic conversion to a sibling `<name>.js` (or convert manually with `/migrate-workflow <name>`, `--dry-run`, or `--all`). Features without a JS module counterpart (`budget()`, `await_user`, per-agent worktree isolation inside a workflow, `/workflow pause`, `/workflow save`, and `--effort`) block conversion or require workarounds.

Map pstack multi-agent playbooks as follows.

- **Single delegated task (`poteto-agent`, `comment-sicko`).** Call `spawn_subagent` with `subagent_type: "pstack:poteto-agent"` or `"pstack:comment-sicko"`, plus `isolation: "worktree"` when writing alongside parent work.
- **`/swarm`.** Spawn all N workers in one turn with parallel `spawn_subagent` calls (`isolation: "worktree"` for writers). For large or multi-stage read-only fan-outs, use a Rhai `parallel()` script via `workflow` on the shell route or `Promise.all(host.agent(...))` in an `Execute` cell on the daemon route. When daemon-route `host.agent` workers write files, give each worker its own output path or git worktree explicitly because `host.agent` has no built-in worktree isolation.
- **`/arena` and `/interrogate`.** Prefer parallel `spawn_subagent` calls with `isolation: "worktree"` so each candidate or adversary gets an isolated checkout and can run tests or repro commands. `host.agent(..., { readonly: true })` blocks shell commands including `git`, so do not set `readonly: true` on adversaries or verifiers that must run commands.
- **Long-running goals and research.** For autonomous multi-round goals with built-in adversarial verification, recommend `/goal <objective>`. For multi-shard research, recommend `/deep-research <query>`.

## Models

Grok Build uses xAI models (`grok-4.5`, `grok-4.6`, `grok-4.7`) by default and supports custom endpoints for third-party providers (Anthropic, OpenAI, Bedrock, Ollama) under `[model.<name>]` in `~/.grok/config.toml`. Run `grok models` or `/models` to list available model IDs.

`spawn_subagent` accepts an optional `model` string from the session's model list and has no separate `reasoning_effort` parameter. Where the active model agent supports inline settings or flat variant IDs, pass them in the model string (such as `grok-4.7[fast=true]` or `grok-4.7-high-fast`). In daemon-route JS workflows, `host.agent` accepts either bracket settings in `model` or a plain `model` with `modelParameters`. In shell-route Rhai workflows, pass per-child `effort`.

If `[features] subagent_model_inheritance = true` (or `GROK_SUBAGENT_MODEL_INHERITANCE=1`) is set and every model in the picker is an xAI model, Grok Build hides the `model` argument on `spawn_subagent` and rejects explicit `model` values. Omit `model` when the schema does not offer it.

| Cursor | Grok Build |
| --- | --- |
| `auto` or `inherit-parent` | Omit `model` so the subagent inherits the parent model. |
| A detected Grok or custom model ID (such as `grok-4.6`, `grok-4.7[fast=true]`, or a configured custom endpoint ID) | Pass as `model` on `spawn_subagent` when the schema lists it, or omit `model` if subagent model inheritance is enabled. |
| An unconfigured Cursor slug (`claude-opus-5-5-high-fast`, `claude-fable-5-2-high`, `gemini-4-neon-xhigh`) | Never pass an unavailable slug. Omit `model` (or use a configured custom model of the same family listed in `spawn_subagent` or `grok models`) and say so. |
| The `pstack-models.mdc` rule, `~/.cursor/rules/pstack-models.mdc` | `~/.grok/rules/pstack-models.md`. Grok Build loads every `*.md` file in `~/.grok/rules/` into every session. If `compat.claude.rules` or `compat.cursor.rules` also loaded a Claude or Cursor `pstack-models` file, prefer `~/.grok/rules/pstack-models.md`. If `~/.grok/rules/pstack-models.md` is missing, fall back to reading `~/.agents/pstack-models.md` without overwriting it. |

Panel roles (`arena` and `interrogate`) that resolve to one model give independent runs, not cross-vendor diversity. State that clearly. Skip arena's cross-vendor judge when no other-vendor model is configured in the session catalog, and say so.

## setup-pstack

Grok Build loads every `*.md` file in `~/.grok/rules/` into every session, so `setup-pstack` writes `~/.grok/rules/pstack-models.md` as plain Markdown with no YAML frontmatter. Follow `setup-pstack` with these changes.

- Detect. Inspect the `model` values listed on `spawn_subagent` and run `grok models` for completeness. Include any configured third-party `[model.<name>]` entries alongside built-in `grok-*` IDs. Never write a Cursor slug that is not in the detected set.
- Old-rule guard. Step 2's pre-`# defaults: 2` migration replaces `grok-*` slugs from old Cursor settings files. Never treat user-chosen `grok-*` entries in `~/.grok/rules/pstack-models.md` as retired Cursor defaults.
- Budget and defaults. If the detected model IDs do not carry an effort suffix (such as bare `grok-4.6`), keep bare model IDs unscaled by budget and tell the user that session effort is set with `/effort` or `--effort`. Where flat effort IDs exist (such as `grok-4.7-high-fast`), scale the effort token on the budget ladder only when the resulting ID is in the detected set. Ask the user which detected model (or `inherit-parent`) replaces unconfigured Cursor defaults, preserving panel entry counts.
- Write. Write `~/.grok/rules/pstack-models.md` with no frontmatter, starting at the first `#` comment line, with `# defaults: 3`, `# budget`, and one line per role. Overwrite the whole file. Never put role lines in `AGENTS.md`, and never overwrite `~/.agents/pstack-models.md` from Grok Build. Under `workspace`, `read-only`, or `strict` sandbox profiles, Grok Build blocks writes to `~/.grok/rules/`; if the write is refused, print the exact file contents and ask the user to save `~/.grok/rules/pstack-models.md` outside the sandbox.

## Paths

| Cursor | Grok Build |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.grok/skills/`, `~/.grok/skills/` (also scans `.agents/skills/`, `~/.agents/skills/`, and `.claude/` or `.cursor/` when compat is enabled) |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `~/.grok/installed-plugins/`, `~/.grok/plugins/`, `.grok/plugins/`, root `plugin.json` (fallback `.grok-plugin/plugin.json`, `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`), and `.grok-plugin/marketplace.json` |
| `.cursor/rules/*.mdc`, always-applied rules | `AGENTS.md`, `.grok/rules/*.md`, and `~/.grok/rules/*.md` (also scans `CLAUDE.md`, `.claude/rules/*.md`, `.cursor/rules/*.{md,mdc}`, and `.cursorrules` when compat is enabled). The model rule lives at `~/.grok/rules/pstack-models.md`. |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | `<pstack>/<path>` when that file exists locally. Read the local copy and never fetch it. Give the user the URL when they need a link. |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | `~/.grok/sessions/<encoded-cwd>/<session-id>/`, where `<encoded-cwd>` is the URL-encoded working directory (or a slug plus hash with a `.cwd` file when longer than 255 bytes). Read `updates.jsonl` for the conversation and tool stream, `chat_history.jsonl` for raw model messages, `summary.json` for metadata, and `subagents/` for child session pointers. Read only the active workspace's folder. |

## Cursor-only features

Grok Build has no Cursor Automations, Bugbot, Cursor cloud agents, or built-in PR tool. When a step needs one, put one line in your reply, `Skipped in Grok Build: <step>. <reason>.`, then go on to the next step. Do not stop, ask, or retry. When a later step needs what the skipped step made, such as a URL or a key, leave a placeholder and name it in the line.

| Cursor | Grok Build |
| --- | --- |
| Cursor Automations, routines, `update_state` routine calls, `api2.cursor.sh/automations` webhooks, routine wakes, and `SendToUser` secret requests | Skip with the line. |
| Bugbot | Skip the Bugbot wait and triage steps with the line. |
| Cursor cloud agents and `environment: "cloud"` | Run locally with `isolation: "worktree"`. |
| Built-in PR tool | Use `gh` via `run_terminal_command`. |
| `/deslop` from `cursor-team-kit` | Reread the diff before commit and cut AI slop yourself. |
