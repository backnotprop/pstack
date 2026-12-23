# Google: Antigravity

Read [the blueprint](./README.md) first for the words and the basis labels.

Checked on 2026-12-22 with Antigravity CLI (`agy`) 1.6.2 (`gemini-4-neon-high`) in isolated throwaway home and workspace directories, plus the Antigravity documentation snapshot (App 2.42.0 and CLI 1.6.2). Validation, install, branch install, reinstall, uninstall, workspace-collision probes, and live `agy -p --no-server` turns (work-gated `SessionStart`, dual opt-outs, `--conversation` resume, `/pstack:setup-pstack`, global `always_on` rule auto-load, `invoke_subagent`, `run_workflow`, and native `/swarm`) all ran. Antigravity App and Antigravity IDE GUI surfaces remain untested.

## Surfaces

| Surface | Harness | `<appDataDir>` | How pstack arrives | Basis |
| --- | --- | --- | --- | --- |
| Antigravity CLI, `agy` | Antigravity | `~/.gemini/antigravity-cli` | A plugin install from a URL, or the `skills` CLI. | ran, docs |
| Antigravity App | Antigravity | `~/.gemini/antigravity` | The same. | docs |
| Antigravity IDE | Antigravity | `~/.gemini/antigravity-ide` | The same. | docs |

Local plugin hooks do not run under `--remote-agent` (docs).

## Install, update, validate

| Step | Command | Basis |
| --- | --- | --- |
| Plugin | `agy plugin install https://github.com/netbrah/pstack` | ran (local path and GitHub branch URL) |
| Install a branch | `agy plugin install https://github.com/netbrah/pstack/tree/<branch>` | ran |
| Update | Re-run `agy plugin install https://github.com/netbrah/pstack`. There is no `agy plugin update` command, and reinstalling overwrites in place even at the same `version`. | ran |
| Remove | `agy plugin uninstall pstack` | ran |
| Plugin, by hand | Put the repository in `.agents/plugins/` for one workspace, or in `~/.gemini/config/plugins/` for all. | ran, docs |
| Standalone skills | `npx skills add netbrah/pstack`. Skills land in `.agents/skills/` or `~/.gemini/config/skills/`. Antigravity App and CLI also read `~/.agents/skills/` at lower priority. | docs |
| Validate | `agy plugin validate .` or `agy plugin validate . --json` | ran |

Antigravity has no third-party repository marketplace file. Only Google's curated official and partner marketplaces exist, and Antigravity's `marketplace.json` schema requires `source: {url, sha256}` (docs, ran).

An installed plugin lands in `~/.gemini/config/plugins/pstack/` and copies the entire repository, including `docs/` and `scripts/` (ran).

## What Antigravity reads and loads

| Part of pstack | What Antigravity does with it | Basis |
| --- | --- | --- |
| `.antigravity-plugin/plugin.json` | Reads it as the native v1 manifest (`agentPluginsSpec: false`), taking precedence over `.gemini-plugin/plugin.json` and root `plugin.json`. Sets `displayName: "pstack"` and `logo: "assets/logo.png"`, clearing the `no logo` note. | ran |
| Root `plugin.json` | Ignored because `.antigravity-plugin/plugin.json` takes precedence. `agy plugin validate` emits one expected multi-tool warning noting that root `plugin.json` is ignored. Its `extensions.com.openai` block causes zero errors or warnings. | ran, docs |
| Root `hooks.json` | Loads the `poteto-mode` `SessionStart` hook (`hooks: 1`, zero hook warnings). | ran |
| `hooks/claude-hooks.json`, `hooks/codex-hooks.json` | Ignores them. (`hooks/hooks.json` is omitted so `agy plugin validate --strict` never warns about an unloaded hook file.) | ran |
| `skills/` | Loads all 60 skills. Live CLI 1.6.2 resolves `/pstack:poteto-mode`, `/pstack:setup-pstack`, and `/pstack:swarm` as `[Slash Command]` (ran); Antigravity docs also mention bare `/<name>`. | ran, docs |
| `disable-model-invocation` in `SKILL.md` | Supported natively (docs, ran). 15 skills are model-invocable and 45 carry `disable-model-invocation: true`; all 60 pass `agy plugin validate` with zero skill warnings (ran). Live CLI 1.6.2 filtering verified that the 15 model-invocable skills appear in the session skill list while the 45 marked skills stay hidden. | docs, ran |
| `agents/comment-sicko.md`, `agents/poteto-agent.md` | Loads both as bundled agents (`agents: 2`) now that this mirror drops the `model:` line from `agents/poteto-agent.md` (matching `backnotprop/pstack` commit `43ce07f`). `agy plugin validate .` exits 0 with zero errors (ran). However, live `agy -p` testing proved that custom `.md` agents omitting `tools:` default to `tools: []` (6 read and messaging tools only, no `write_file`, `edit_file`, or `run_command`), so `docs/harness/antigravity.md` maps write and shell delegates (`poteto-agent`, and `comment-sicko` when deleting comments) to `TypeName: "self"` (ran). | ran, docs |
| `docs/`, `README.md`, `scripts/` | Copies them in full into `~/.gemini/config/plugins/pstack/`, so `docs/harness/antigravity.md` and `scripts/session-start.mjs` are on disk. | ran |
| `.agents/plugins/marketplace.json` | Zero collision. Ignored by `agy plugin validate` and skipped when this repository is opened as a trusted workspace alongside sibling plugins in `.agents/plugins/`. | ran |
| `.claude-plugin/`, `.cursor-plugin/`, `.grok-plugin/` | Ignores them. | ran |

## The native manifest and SessionStart hook

Antigravity checks `.antigravity-plugin/plugin.json`, then `.gemini-plugin/plugin.json`, then root `plugin.json` (ran). A pure `.claude-plugin/plugin.json` does not load directly without `agy plugin install` conversion (ran).

This mirror ships [`.antigravity-plugin/plugin.json`](../../.antigravity-plugin/plugin.json) with `$schema: "https://antigravity.google/schemas/v1/plugin.json"`, `displayName: "pstack"`, and `logo: "assets/logo.png"`, alongside native root [`hooks.json`](../../hooks.json). Keeping root `plugin.json` on Agent Plugins 1.0.0 avoids the Agent Plugins 1.1.0 compatibility break (`agy <1.6.1` and App `<2.39.0` reject 1.1.0 plugins, and Cursor, Claude Code, Codex, and Grok Build do not load 1.1.0 portable hooks) (docs, ran).

Root `hooks.json` declares a flat `SessionStart` array under `poteto-mode` running `node ./scripts/session-start.mjs --harness antigravity` with a 10-second timeout (`scripts/session-start.mjs` carries mode `0755`, as `build-plugins.md` requires) (ran, docs):

- Antigravity runs plugin hooks with `cwd` set to `<pluginRoot>`. Omitting `${PLUGIN_ROOT}` from `command` avoids a validator warning for older Antigravity versions (ran). `agy plugin validate .` exits 0 with zero errors (`agents: 2`, `hooks: 1`, `skills: 60`, `agentPluginsSpec: false`) and emits only the single expected multi-tool warning that root `plugin.json` is ignored (`--strict` exits 1 strictly on that warning, with zero errors) (ran).
- `scripts/session-start.mjs` emits strict camelCase JSON `{"injectSteps":[{"systemMessage":{"systemMessage":"..."}}]}` with a work-gated instruction under 1,000 characters even on 133-character spaced plugin paths (709 characters at the repo root and 891 characters on a 133-character spaced path, printing `Plugin root: <pluginRoot>` once followed by relative paths). It directs the agent to read `skills/poteto-mode/SKILL.md` and `docs/harness/antigravity.md` before its first tool call (reading or editing files, commands, planning, review, or agents), skipping a file only if its full text is already in context, and to start every subagent prompt with `Read <pluginRoot>/skills/poteto-mode/worker.md before anything else.`. Any unknown stdout key causes protojson deserialization to fail open (docs).
- Subagents and `run_workflow` parallel agents both pass the parent's `rootConversationId` to `SessionStart` (`rootConversationId !== conversationId`), so `scripts/session-start.mjs` structurally skips them with `{}` (ran). Native `swarm` workers and `--conversation <id>` resumed turns fire zero `SessionStart` hooks (ran). The payload opens with a text guard for spawned workers, teammates, and workflow agents, and tells a non-worker to stay single-agent on casual prompts and to follow the adapter before spawning agents, workflows, or swarms.
- Missing or unknown `--harness` flags, empty or TTY stdin, malformed JSON, and non-object JSON all fail open to `{}` with exit `0`, so malformed stdin cannot bypass skip guards (ran).
- Set `PSTACK_DISABLE_SESSION_HOOK=1` (or `true`, case-insensitive, while `0` and `false` keep the hook active) or create `~/.agents/pstack-session-hook-off` to opt out while keeping `/poteto-mode` as the manual slash skill. The sentinel file supports GUI apps launched from the macOS Dock or Spotlight that do not inherit shell environment variables.
- Root `hooks.json` invokes bare `node`. On macOS, Antigravity App and Antigravity IDE launched from the Dock or Spotlight inherit launchd's minimal `PATH`, so users whose `node` comes only from `nvm` or another shell-managed version manager need `node` on launchd's `PATH` or symlinked at `/usr/local/bin/node` or `/opt/homebrew/bin/node`. Otherwise the hook exits 127 and fails open silently (untested in App and IDE).
- `agy plugin install` from the CLI enables immediately (ran). Interactive `/plugin` (CLI 1.6.2) and Antigravity App (2.42.0) show a hook review confirmation prompt before enabling plugins with local shell hooks (docs). In App Restricted Mode, globally installed plugin hooks run, while workspace plugin hooks wait for workspace trust (docs).

## Runtime

The adapter is [`docs/harness/antigravity.md`](../harness/antigravity.md). Key facts that shape it:

- `invoke_subagent` accepts four `Model` tiers (`inherit`, `flash_lite`, `flash`, `pro`), plus any Gemini model enabled in the model picker on CLI 1.6.2 when the main conversation uses a Gemini model on a personal Google Account (docs). Custom agent frontmatter (`agents/*.md`) accepts only those four tiers or an omitted `model:` key (ran). The reasoning budget effort ladder does not apply to tiers because tiers carry no effort token. Exact `agy models` slugs apply to `/swarm` workers and `agy -p --model`.
- `setup-pstack` writes `~/.gemini/config/rules/pstack-models.md` with required YAML frontmatter (`trigger: always_on` and `description: pstack per-role model choices (overrides skill defaults)`). Antigravity CLI loads global `always_on` rules automatically (`ran`, while Antigravity App and Antigravity IDE global rule auto-loading is `untested`). Antigravity never overwrites `~/.agents/pstack-models.md` because Codex, Pi, OpenCode, and Grok share that file. If no `pstack-models` rule is loaded, the agent falls back to reading `~/.agents/pstack-models.md` and maps foreign `<model> <effort>` values to `"inherit"` or `"pro"`.
- `poteto-agent` loads natively on plugin installs (`TypeName: "poteto-agent"`) now that `agents/poteto-agent.md` omits the `model:` line completely (not `model: inherit`, which would override `CLAUDE_CODE_SUBAGENT_MODEL` in Claude Code) (ran, docs). Standalone installs fall back to `TypeName: "self"`.
- Antigravity has a built-in `/swarm` command, and its docs disagree on whether plugin skills use `/<name>` or `/pstack:<name>`. The adapter keeps the direct-read fallback for `skills/swarm/SKILL.md` on both plugin and standalone installs. It authorizes skill-driven native `swarm` calls, gating cross-vendor model pinning on validated slugs in the user's `pstack-models.md` or message (ran in CLI 1.6.2, docs).
- `update_steps` is not offered in every session toolset, so the adapter falls back to keeping the checklist in the reply when `update_steps` is absent (docs).

## Agent-callable and user-only capabilities

| Capability | Who can start it | Execution and isolation | Model control | Basis |
| --- | --- | --- | --- | --- |
| Subagents (`invoke_subagent`, `send_message`, `manage_subagents`, `define_subagent`) | Agent-callable tool. The user can message an active or idle subagent via UI or CLI `@<name>`. | Async background, clean slate, parent, child, and peer messaging, max nesting depth 10. Workspaces `inherit`, `branch`, or `share`. `kill` cleans temporary worktrees. | Four tiers (`inherit`, `flash_lite`, `flash`, `pro`), plus enabled Gemini picker models on CLI 1.6.2 personal Gemini sessions. No cross-vendor pinning. | docs |
| Dynamic workflows (`run_workflow` and `/run-workflow`) | Both agent-callable tool and user slash command (App, CLI, and Python SDK, not Antigravity IDE). | Embedded Python script with `phase`, `agent`, `parallel`, `pipeline`, `call_tool`, `trajectory`, and `with_budget`. Unhandled errors in `parallel()` cancel siblings. `branch` and `share` workspaces are deleted on agent exit, and peer messaging is absent. | Four tiers (`inherit`, `flash_lite`, `flash`, `pro`). | docs |
| Scheduled runs (`schedule` and `/schedule`) | Both agent-callable tool and user slash command. | One-shot timers or recurring cron wakeups. | Session model. | docs |
| Swarm (`/swarm`, `swarm`, `post_message`, `read_board`, `swarm_wait`) | User starts with `/swarm`, or an agent invokes `swarm` directly when a skill explicitly instructs it (proven live without `/swarm` in CLI 1.6.2). | Main chat coordinates over a shared public message board with `@mentions`. Idle workers sleep at zero tokens. Workspaces `inherit`, `share`, or `branch` (`kill` deletes `share` and `branch`). | Any model in the account picker per worker (`swarm(action="models")` lists available models with live quotas), including cross-vendor coding and verification. Pin non-parent models only when configured in `pstack-models.md` or requested by the user. | ran, docs |
| Boost (`/boost`) | Native slash command on paid plans (`invoke_subagent(TypeName="boost")` rejected, ran). Callable programmatically through `agy-mcp` (`agy_start` `mode: "boost"`) when `agy-mcp` is installed. | Multi-phase deep reasoning and challenge-fix-verify pipeline in isolated subagent contexts. | Managed by the pipeline. | ran, docs |
| Teamwork (`/teamwork`, `invoke_subagent(TypeName="teamwork")`) | User slash command on paid plans, and callable via `invoke_subagent(TypeName="teamwork", Prompt="[skip-interview] Working directory: <abs-path>. ...")` (proven live end to end in CLI 1.6.2). Unlisted dispatch target, so fall back to recommending `/teamwork` if rejected. | Autonomous multi-milestone team with Sentinel, Orchestrator, Implementer, and verification gates. Passing an explicit `Working directory:` keeps files in the workspace instead of `~/teamwork_projects/`. | Managed by Teamwork roles. | ran, docs |
| Goal (`/goal`), Plan (`/plan`), Grill me (`/grill-me`) | Native slash commands (`invoke_subagent(TypeName="goal")` rejected, ran). `/goal` is callable programmatically through `agy-mcp` (`agy_start` `mode: "goal"` with explicit `timeout`) when installed. | Single-thread goal stop loop, read-only implementation plan approval, or interactive design clarification. | Session model. | ran, docs |
| Orchestrator (`/model` picker) | User-only model choice (Pro, Ultra, Enterprise). | Single chat pairing a frontier planner with a fast executor. | Fixed or configured planner and executor pair. | docs |

## pstack skill to native feature mapping

| pstack skill or playbook | Antigravity mapping | Notes | Basis |
| --- | --- | --- | --- |
| `swarm` | `invoke_subagent` up to 3 workers, `run_workflow` for scripted fan-out or staged pipelines, or native `swarm` for peer coordination and user-configured cross-vendor workers. | Read `skills/swarm/SKILL.md` directly if built-in `/swarm` takes precedence. | ran, docs |
| `arena` | Native `swarm` when `pstack-models.md` configures validated cross-vendor slugs (`claude-opus-5-5-high`, `gemini-4-neon-xhigh`), otherwise single-vendor `invoke_subagent` or `run_workflow`. | Skip the cross-vendor judge when only one vendor ran, and keep merge in the lead. Clean up ephemeral review workers with `swarm(action="kill")`. | ran, docs |
| `interrogate` | Native `swarm` for cross-vendor adversaries configured in `pstack-models.md`, otherwise `run_workflow` or `invoke_subagent`. | Never map to `/boost`, because `/boost` applies fixes. | ran, docs |
| `architect`, `blast-radius` | Single thread, escalating to `arena` when broad or contested. | Keep single-thread reasoning until fan-out is earned. | docs |
| `figure-it-out` | `invoke_subagent`, `run_workflow`, or `invoke_subagent(TypeName="teamwork", Prompt="[skip-interview] Working directory: <abs-path>. ...")` for multi-milestone projects. | Recommend `/goal` or `/teamwork`, or use `agy-mcp` (`agy_start`) when installed. | ran, docs |
| `feature`, `bug-fix`, `perf-issue`, `refactoring`, `hillclimb` | One fresh `TypeName: "self"` delegate per round via `invoke_subagent`. | Use `agy-mcp` `mode: "boost"` when installed, or recommend `/boost` for a hard, tightly coupled bug. | ran, docs |
| `eval` | `run_workflow` across cells, or native `/swarm` or headless `agy -p --model` for cross-vendor trials. | `invoke_subagent` alone cannot pin cross-vendor models. | docs |
| `autonomous-run` | `schedule` tool for timers and recurring wakes. | Suggest `/goal` for long verifiable runs. | docs |
| `autopilot-full`, `autopilot-stack` | User-started `/swarm` when available. Otherwise use `invoke_subagent` owners with `Workspace: "branch"` or `"share"`, `run_workflow` verification, and `schedule` for the root loop. | Clean up `branch` and `share` work only after landing it. | docs |
| `multi-phase-plan` | Suggest `/plan`, paired with `/grill-me` for open design decisions. | Both stay read-only until user approval. | docs |

## Done

- [`.antigravity-plugin/plugin.json`](../../.antigravity-plugin/plugin.json), native v1 manifest with `displayName`, `homepage`, `repository`, and `logo`.
- Root [`hooks.json`](../../hooks.json) and shared [`scripts/session-start.mjs`](../../scripts/session-start.mjs) for work-gated poteto-mode activation on `SessionStart` with dual opt-out (`PSTACK_DISABLE_SESSION_HOOK` and `~/.agents/pstack-session-hook-off`).
- Dropped `model:` line in [`agents/poteto-agent.md`](../../agents/poteto-agent.md) (matching `backnotprop/pstack` commit `43ce07f`), so `poteto-agent` loads natively and `agy plugin validate .` exits 0 with zero errors.
- Updated [`docs/harness/antigravity.md`](../harness/antigravity.md), [`skills/setup-pstack/SKILL.md`](../../skills/setup-pstack/SKILL.md), [`skills/poteto-mode/SKILL.md`](../../skills/poteto-mode/SKILL.md), and [`README.md`](../../README.md).
- Structural checks in `mirror-assets/packaging-check.py` and unit tests in `mirror-assets/test-session-start.mjs`.

## Options not taken

| Option | Adds | State |
| --- | --- | --- |
| Agent Plugins 1.1.0 portable `hooks.json` | Portable hook schema in root `hooks.json`. | Not taken. Requires bumping root `plugin.json` `$schema` to 1.1.0 and enabling 1.1 flags, which breaks `agy <1.6.1`, App `<2.39.0`, and other harnesses (ran, docs). |
| `suggestedPrompts` in `.antigravity-plugin/plugin.json` | Starter prompts in Antigravity UI. | Left out. Starter prompt behavior is untested, and 45 of 60 skills remain explicit-only (15 are model-invocable). |
| Root `agents.json` override for `poteto-agent` | A second copy of `poteto-agent.md` under `mirror-assets/`. | Not taken. Dropping `model:` in `agents/poteto-agent.md` fixes validation directly, whereas `agents.json` alone left the upstream `validate` error intact (ran). |

## Open questions

- Do Antigravity App and Antigravity IDE auto-load `~/.gemini/config/rules/pstack-models.md` with `trigger: always_on`, as Antigravity CLI 1.6.2 does (untested)?
- How does the interactive hook review dialog display pstack's `SessionStart` hook in Antigravity App 2.42.0, and does a Dock-launched App fail open when `node` lives only in `nvm` (untested)?

## Sources

| Source | Used for | Opened |
| --- | --- | --- |
| `agy` CLI 1.6.2 | `plugin validate`, `plugin install`, branch install, reinstall, uninstall, `plugin list`, `agents`, `changelog`, workspace collision probes, global `always_on` rule loading. | Yes, ran on 2026-12-22. |
| Antigravity documentation snapshot (`plugins.md`, `build-plugins.md`, `hooks.md`, `marketplace.md`, `rules.md`, `skills.md`, `subagents.md`, `dynamic-workflows.md`, `swarm.md`, `boost.md`, `teamwork.md`, `plan.md`, `commands/goal.md`, `commands/grill-me.md`, `learn/choosing-an-agent-pattern.md`, `slash-commands.md`, `customization-discovery.md`, `workspace-trust.md`, `migration/claude-code.md`) | Native v1 manifest, `hooks.json` contract, `disable-model-invocation`, global `always_on` rules, multi-agent capabilities, `<appDataDir>` paths, interactive hook review, `--remote-agent`, slash-command prefix contradiction. | Yes, local snapshot on 2026-12-22. |
| Built-in `agy-customizations` and `run-workflow` skill docs (`plugins.md`, `hooks.md`, `run-workflow/SKILL.md`) | Plugin manifest, hook reference, and `run_workflow` `parallel()`, `with_budget`, and ephemeral workspace rules. | Yes, local CLI 1.6.2 copy on 2026-12-22. |
| [`docs/harness/antigravity.md`](../harness/antigravity.md) | Runtime adapter mappings. | Yes. |
| [vercel-labs/skills, `docs/agents.md`](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) | Where standalone skills land. | Yes, at `d6a9216`. |

Google DeepMind sits on the steering committee of the Agent Plugins specification (docs).
