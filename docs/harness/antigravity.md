# pstack in Antigravity

pstack skills use Cursor names. This reference covers Google Antigravity across Antigravity CLI (`agy`), Antigravity App, and Antigravity IDE. Read this file once per session, then map each Cursor name in a skill with the tables below. `<pstack>` means the folder that holds `skills/` and `docs/`. If a Cursor field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

Install pstack as a plugin or as standalone skills:

- Plugin install. Run `agy plugin install https://github.com/netbrah/pstack`, or place the repo in `.agents/plugins/` for a workspace or `~/.gemini/config/plugins/` for a global install. To install a branch, run `agy plugin install https://github.com/netbrah/pstack/tree/<branch>`. To update, run `agy plugin install https://github.com/netbrah/pstack` again. Antigravity has no `agy plugin update` command, and reinstalling overwrites the existing install in place even at the same `version`. Antigravity loads `.antigravity-plugin/plugin.json` ahead of root `plugin.json`, copies the full repository including `docs/`, and registers all 60 skills, both bundled agents (`comment-sicko` and `poteto-agent`), and root `hooks.json`. Antigravity CLI resolves plugin slash commands as `/pstack:<name>` (docs also mention `/<name>`), and built-in commands take precedence over bare skill names. Read `<pstack>/skills/swarm/SKILL.md` directly if built-in `/swarm` takes precedence.
- Standalone skill install. Run `npx skills add netbrah/pstack` to install skills into `.agents/skills/` or `~/.gemini/config/skills/`. Type standalone skills as `/<name>`. This install has no `docs/` folder, no `agents/` folder, and no `hooks.json` `SessionStart` hook. Read `<pstack>/skills/swarm/SKILL.md` directly if built-in `/swarm` takes precedence.

## SessionStart hook

On a plugin install, root `hooks.json` runs `node ./scripts/session-start.mjs --harness antigravity` on `SessionStart`. The hook injects a system message that activates poteto-mode automatically and keeps `/poteto-mode` as the single manual slash skill.

- Work-gated read. The injected note directs you to read `<pstack>/skills/poteto-mode/SKILL.md` and `<pstack>/docs/harness/antigravity.md` in full before your first tool call on a task (inspecting or editing repo files, running commands, planning, reviewing, or starting an agent), skipping a file only if its full text is already in context, and to start every subagent prompt with `Read <pstack>/skills/poteto-mode/worker.md before anything else.`. Casual questions that need no tool call pay zero file reads, while read-only playbooks such as Investigation and code review activate poteto-mode.
- Delegated-worker guard. Subagents are skipped structurally when `rootConversationId` differs from `conversationId`. The injected note also opens with an explicit skip guard for spawned workers, teammates, and workflow agents so they follow their assigned brief instead of loading coordinator instructions.
- Single-agent default. The injected note tells a non-worker to stay single-agent on casual prompts and to follow this adapter before spawning agents, workflows, or swarms.
- Dual opt-out. To turn off automatic activation, set `PSTACK_DISABLE_SESSION_HOOK=1` (or `true`, case-insensitive, while `0` and `false` keep the hook active) in the environment, or create `~/.agents/pstack-session-hook-off`. Use the sentinel file for GUI apps launched from the macOS Dock or Spotlight that do not inherit shell environment variables.
- Hook review and remote runs. Interactive `/plugin` (CLI 1.6.2) and Antigravity App (2.42.0) show a hook review confirmation prompt before enabling plugins with local shell hooks. Local plugin hooks do not run under `--remote-agent`.
- macOS GUI `node` `PATH`. Root `hooks.json` runs `node`. GUI apps launched from the macOS Dock or Spotlight inherit launchd's minimal `PATH`, so users whose `node` comes only from `nvm` or another shell-managed version manager need `node` on launchd's `PATH` or linked at `/usr/local/bin/node` or `/opt/homebrew/bin/node`. Otherwise the hook exits 127 and fails open silently.

## Tools

| Cursor | Antigravity |
| --- | --- |
| `Task` | Follow the Multi-agent routing ladder below: `invoke_subagent` (`TypeName`, `Role`, `Prompt`, optional `Model`, `Workspace`) for a single focused task, `run_workflow` for scripted fan-out or pipelines (wrap `await agent(...)` in `try ... except Exception:` inside an `async def` passed to `parallel()` if dropouts must not cancel siblings), native `swarm` for pstack skills that call for it or active `/swarm` sessions, `invoke_subagent` with `TypeName: "teamwork"` and `[skip-interview]` for multi-milestone builds, or an MCP tool ending in `agy_start` (`agy-mcp`) with background `agy_wait` for `/boost`, `/goal`, or cross-repo jobs. Use `send_message`, `manage_subagents`, and `define_subagent` to message, list, kill, or define transient subagents. Do not suppress native `swarm`. |
| `AskQuestion` | `ask_question`. In headless `agy -p` mode it is absent, so ask in plain text or follow autonomous-run rules. |
| Open a todolist, or copy steps into the todolist tool | Use `update_steps` when the session offers `update_steps` for lists of 3 to 12 imperative steps. Otherwise keep the checklist in your reply and update it at each phase. |
| Run another pstack skill (`/name` or "the **name** skill") | `read_file` on `<pstack>/skills/<name>/SKILL.md` and follow it. When you ask the user to type a skill on a plugin install, note that Antigravity docs list both `/pstack:<name>` and `/<name>`. On a standalone skill install, write `/<name>`. For `swarm`, read `<pstack>/skills/swarm/SKILL.md` directly if built-in `/swarm` takes precedence. |
| `/loop` | `schedule` with `DurationSeconds` for a one-shot timer or `CronExpression` for a recurring cron, or the `/schedule` slash command. |
| `control-ui` | Built-in `browser` subagent (`/browser`) for web UI checks, screenshots, and console or network inspection. Use Playwright or CDP where needed. |
| `control-cli` | `run_command`. Use tmux or a PTY for interactive TUIs. |
| `create-skill` | Built-in `agy-customizations` skill (`/agy-customizations`), or follow the Agent Skills format at agentskills.io. |
| `Grep`, `Glob` | Built-in search tools when the session offers them, or `run_command` with `rg`. |

## Subagent fields

| Cursor | Antigravity |
| --- | --- |
| `subagent_type: generalPurpose` | `TypeName: "self"`. It inherits the parent's toolset and system prompt. |
| `poteto-agent` | Although Antigravity loads `agents/poteto-agent.md` after this mirror drops its `model:` line, Antigravity custom agents that omit `tools:` default to `tools: []` (read and messaging tools only, with no `write_file`, `edit_file`, or `run_command`). For any code-writing, edit, or shell task, spawn `invoke_subagent` with `TypeName: "self"` instead. Start `Prompt` with `"Read <pstack>/skills/poteto-mode/worker.md before anything else."`, then `"Read <pstack>/skills/poteto-mode/SKILL.md in full, including its Principles section, before any work."` |
| `comment-sicko` | Bundled `TypeName: "comment-sicko"` also omits `tools:`, so it has read and messaging tools only. Use `TypeName: "comment-sicko"` only for report-only comment audits. When Comment Sicko must delete comments or edit files, or on a standalone install, spawn `TypeName: "self"` with `<pstack>/skills/no-comments/references/comment-sicko.md` verbatim, then the scope. |
| `readonly: true` | `TypeName: "research"`. It runs in a read-only sandbox with no network access. When the task needs MCP tools or network access without file edits, use `TypeName: "self"`, tell it not to edit files, and check `git status` afterward. |
| `readonly: false` | `TypeName: "self"`. It keeps write tools, shell access, and MCP servers. |
| `environment: "cloud"` | `Workspace: "branch"` for an isolated clone, or `Workspace: "share"` for an isolated working copy that shares repository storage. Name the branch or commit the worker checks out. |
| `environment: "local"` | `Workspace: "inherit"` (default). |
| `cloud_base_branch: <b>` | Set `Workspace` to `"branch"` or `"share"`, and tell the subagent to check out `<b>` first. |
| `run_in_background: true` | Omit. `invoke_subagent` always runs in the background and notifies you when it finishes. Do not poll. |
| `resume` | Follow poteto-mode's fresh-subagent default. When the task must reuse an active or idle subagent, message its `conversationId` with `send_message` instead of calling `invoke_subagent`. |
| `file_attachments` | List the file paths in `Prompt`. |

## Multi-agent routing

Stay single-agent on everyday coding and quick questions. Escalate along this ladder only when the task fits:

1. **Focused side task.** Use `invoke_subagent` (`TypeName: "self"` for edits or shell, `"research"` for read-only).
2. **Scripted fan-out, staged pipeline, or single-vendor implement-challenge loop.** Use `run_workflow` (`parallel`, `pipeline`, `with_budget`).
3. **Peer coordination across parallel tracks or cross-vendor review seats (`swarm`, `arena`, `interrogate`, independent design or diff review).** Call Antigravity's native `swarm` tool when a pstack skill calls for it or a `/swarm` session is already active. Clean up ephemeral review workers with `swarm(action="kill")` once their results are collected. Pin a non-parent cross-vendor `model` only when that exact slug appears in the user's `~/.gemini/config/rules/pstack-models.md` or the user's message, validated against `swarm(action="models")` (with any `-fast` suffix removed). Never pass a skill-default Cursor slug (such as `claude-opus-5-5-high-fast` or `claude-fable-5-2-high`) to `swarm` or `invoke_subagent`. When `pstack-models.md` holds only tiers (`inherit-parent`, `auto`, `pro`, `flash`, `flash_lite`) or has no validated slug for the role, omit `model` on `swarm` (or use `invoke_subagent` or `run_workflow`), state the single-vendor limitation, and note that `/setup-pstack` can configure cross-vendor `swarm` seats.
4. **Multi-milestone, hours-to-days project.** On paid plans, `invoke_subagent` accepts `TypeName: "teamwork"` with a leading `[skip-interview]` parameter (proven live end to end on `agy` 1.6.2). Always include `Working directory: <abs-path>.` right after `[skip-interview]` so Teamwork works inside the target workspace instead of creating `~/teamwork_projects/`. Because `teamwork` is an unlisted paid-plan dispatch target, fall back to recommending `/teamwork <goal>` if `invoke_subagent` rejects it.
5. **Hard bugs, race conditions, algorithms, coupled refactors (`/boost`), non-yielding objectives (`/goal`), or cross-repo and multi-day factory jobs.** Neither `/boost` nor `/goal` is callable via `invoke_subagent`. When the session exposes an MCP tool whose name ends in `agy_start` (from `agy-mcp`), invoke it (`mode: "boost"`, `"goal"`, `"swarm"`, `"teamwork"`, `"workflow"`, or `"plain"`, passing an explicit `timeout` for `"goal"` and `"teamwork"`), then attach `agy_wait` (background task wake). Without `agy-mcp`, run an autonomous implement-and-challenge loop via `run_workflow` or cross-vendor `swarm`, and recommend `/boost <task>` or `/goal <objective>` when native modes fit.

## Models

`invoke_subagent` accepts the four `Model` tiers (`"inherit"`, `"flash_lite"`, `"flash"`, and `"pro"`). In Antigravity CLI 1.6.2, `invoke_subagent` also accepts any Gemini model enabled in the model picker when the main conversation uses a Gemini model on a personal Google Account. Custom agent frontmatter (`agents/*.md`) accepts only the four tiers (`inherit`, `flash_lite`, `flash`, and `pro`) or an omitted `model:` key. Never pass a Cursor slug, a cross-vendor `swarm` slug, or a foreign `<model> <effort>` value to `invoke_subagent`. The reasoning budget effort ladder does not apply to tiers (`inherit-parent`, `auto`, `pro`, `flash`, `flash_lite`) because tiers carry no effort token.

| Cursor | Antigravity |
| --- | --- |
| `auto` or `inherit-parent` | `Model: "inherit"`, or omit `Model` (for `invoke_subagent` or `swarm`). |
| Tier value (`pro`, `flash`, `flash_lite`) | Pass as `Model` to `invoke_subagent`, or omit `model` on `swarm`. |
| Validated account slug in user `pstack-models.md` (such as `claude-opus-5-5-high`, `gemini-4-neon-xhigh`) | Route through native `swarm` with `model: "<slug>"` after confirming the slug in `swarm(action="models")` (drop `-fast`). Never pass it to `invoke_subagent`. |
| Unconfigured Cursor slug (`claude-opus-5-5-high-fast`, `claude-fable-5-2-high`, `gemini-4-neon-xhigh`) | Never pass the Cursor slug raw. Use `Model: "inherit"` or `"pro"` on `invoke_subagent`, or omit `model` on `swarm`, and say so. |
| Fast or lightweight sweeps, such as transcript slicing | `Model: "flash"` or `Model: "flash_lite"` on `invoke_subagent` or `run_workflow`. |
| The `pstack-models.mdc` rule, `~/.cursor/rules/pstack-models.mdc` | `~/.gemini/config/rules/pstack-models.md` with YAML frontmatter (`trigger: always_on` and `description: pstack per-role model choices (overrides skill defaults)`). Antigravity CLI loads it automatically into every session (Antigravity App and Antigravity IDE global rule auto-loading is untested). If no `pstack-models` rule appears in your loaded rules, fall back to reading `~/.agents/pstack-models.md` if it exists, and map any foreign `<model> <effort>` values to `"inherit"` or `"pro"` rather than passing foreign slugs to `invoke_subagent`. Never overwrite `~/.agents/pstack-models.md` from Antigravity. |

## setup-pstack

Antigravity CLI loads global rule files from `~/.gemini/config/rules/` when they carry valid `trigger` YAML frontmatter (App and IDE global rule auto-loading is untested). Follow `setup-pstack` with these changes:

- Detect. Detect two classes separately: (1) portable tiers for `invoke_subagent` roles (`inherit-parent`, `auto`, `pro`, `flash`, `flash_lite`, plus enabled Gemini picker models on CLI 1.6.2 in a Gemini session on a personal Google Account), and (2) exact account slugs for cross-vendor `swarm` roles by calling `swarm(action="models")` (or running `agy models`), such as `claude-opus-5-5-high` and `gemini-4-neon-xhigh`. Never write Cursor slugs (such as `-fast` or `claude-fable-*`) into the settings file.
- Budget. The budget effort ladder does not apply to bare tiers (`inherit-parent`, `auto`, `pro`, `flash`, `flash_lite`), so keep tier roles unscaled. For `swarm` slugs that carry an effort suffix (`-low`, `-medium`, `-high`, `-xhigh`), pick only suffixes confirmed in `swarm(action="models")`.
- Defaults. Keep `invoke_subagent` roles (`feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose`) on `inherit-parent` or a tier (`pro`, `flash`, `flash_lite`). For cross-vendor panel and swarm roles (`arena runners`, `arena cross-judge pool`, `swarm workers`, `interrogate reviewers`), offer the detected `swarm(action="models")` cross-vendor slugs (for example `claude-opus-5-5-high` and `gemini-4-neon-xhigh`) or `inherit-parent`. Recording a validated slug here is the user's explicit model choice authorizing cross-vendor `swarm` workers.
- Write. Write `~/.gemini/config/rules/pstack-models.md` with YAML frontmatter containing `trigger: always_on` and `description: pstack per-role model choices (overrides skill defaults)`, then the comment lines, the `# defaults: 3` line, the `# budget` line, and one line per role from step 5. Overwrite the whole file. Never write or overwrite `~/.agents/pstack-models.md` from Antigravity because Codex, Pi, and OpenCode share that file (and Grok Build falls back to it). If no `pstack-models` rule appears in loaded rules later, fall back to reading `~/.agents/pstack-models.md` and map foreign `<model> <effort>` values to `"inherit"` or `"pro"`.

## Paths

| Cursor | Antigravity |
| --- | --- |
| `.cursor/skills/` | `.agents/skills/` at the workspace root and ancestor directories up to the repository root (`.agent/skills/` is legacy). |
| `~/.cursor/skills/` | `~/.gemini/config/skills/`, shared by Antigravity App and Antigravity CLI. Both also read `~/.agents/skills/` at lower priority. Antigravity CLI also reads `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/`. |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `~/.gemini/config/plugins/` for global installs or `.agents/plugins/` for workspace installs. Plugin manifests use `.antigravity-plugin/plugin.json`, `.gemini-plugin/plugin.json`, or root `plugin.json` (in that precedence order). Plugin hooks live in root `hooks.json`. |
| `.cursor/rules/*.mdc`, always-applied rules | Use `AGENTS.md` or `GEMINI.md` for always-on rules with no frontmatter, or `~/.gemini/AGENTS.md` and `~/.gemini/config/AGENTS.md` globally. Rule files also live in `.agents/rules/*.md` (workspace) and `~/.gemini/config/rules/*.md` (global) with YAML frontmatter (`trigger` set to `always_on`, `model_decision`, `glob`, or `manual`). Antigravity ignores `.mdc` files. |
| Custom subagents (`agents/*.md`) | `.agents/agents/<name>.md` or `.agents/agents/<name>/agent.md` for workspace agents, `~/.gemini/config/agents/<name>.md` for global agents, or `<plugin>/agents/<name>.md` for plugin agents. A plugin can also declare custom agent folders in root `agents.json`. |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | `<pstack>/<path>` when that file exists locally. Read the local copy and never fetch it. Give the user the URL when they need a link. |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` (compact) and `transcript_full.jsonl` (full). `<appDataDir>` is `~/.gemini/antigravity-cli` for Antigravity CLI, `~/.gemini/antigravity` for Antigravity App, and `~/.gemini/antigravity-ide` for Antigravity IDE. Run `agy conversations list` to list saved conversations. Read only the active workspace's sessions. |

## Cursor-only features

Antigravity has no Cursor Automations, Bugbot, Cursor cloud agents, or built-in PR tool. When a step needs one, put one line in your reply, `Skipped in Antigravity: <step>. <reason>.`, then go on to the next step. Do not stop, ask, or retry. When a later step needs what the skipped step made, such as a URL or a key, leave a placeholder and name it in the line.

| Cursor | Antigravity |
| --- | --- |
| Cursor Automations: routines, `update_state` routine calls, `api2.cursor.sh/automations` webhooks, routine wakes, and `SendToUser` secret requests | Skip with the line. |
| Bugbot | Bugbot comments on a GitHub PR are ordinary review threads, so triage them with `gh`. Skip a step that starts, waits for, or configures Bugbot. |
| Cursor cloud agents | `environment: "cloud"` maps to `Workspace: "branch"` or `"share"`, as in Subagent fields. Skip a step that needs Cursor's cloud dashboard or machine. |
| A built-in PR tool | Use the forge command that the step gives, such as `gh pr create`. That is not a skip, so write no line. |
