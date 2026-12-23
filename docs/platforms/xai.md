# xAI: Grok Build

Read [the blueprint](./README.md) first for the words and the basis labels.

Checked on 2026-12-22 with Grok Build 2.0.21 (`public 1.0.112`) in a throwaway home directory, building on earlier 2026-12-12 checks on Grok Build 1.0.106 and [xai-org/grok-build](https://github.com/xai-org/grok-build) at commit `2bdd1d6`. Validation, cross-harness collision probes, and live `SessionStart` execution against a local `/v1/responses` capture stub ran (ran). No signed-in live model turn was run (untested). pstack has a marketplace file for Grok Build and no adapter yet. This page holds the probes, the marketplace file, the hook findings, and the plan.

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
| `agents/` | Registers both subagents as `pstack:<name>`. | ran |
| `disable-model-invocation` in `SKILL.md` | Honors it, so Grok Build needs no second file as Codex does. | docs |
| `hooks/hooks.json`, `.mcp.json`, `commands/` | Grok Build loads `hooks/hooks.json` in Claude Code's nested matcher-group format (accepting `sessionStart` as an alias and rejecting Cursor's flat array format at runtime). pstack omits `hooks/hooks.json`, `.mcp.json`, and `commands/`. | ran, docs |
| `.antigravity-plugin/plugin.json`, root `hooks.json`, `hooks/claude-hooks.json`, `hooks/codex-hooks.json`, `extensions.com.openai` in root `plugin.json` | Ignores them cleanly. `grok plugin validate` exits 0 with zero warnings, and `grok inspect --json` loads 60 skills and both subagents. | ran |

A plugin stays off until the user installs and enables it. Its skills, hooks, and MCP servers stay inactive until the user trusts it, which `--trust` does at install (docs, ran).

## Why pstack ships no Grok Build SessionStart hook

Grok Build loads and runs plugin `SessionStart` hooks from `hooks/hooks.json`, but `SessionStart` cannot inject context into the model prompt (docs, ran).

- `docs.x.ai/build/features/hooks.md` classifies `SessionStart` as a passive event whose stdout is ignored (docs).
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

## Runtime names collected so far

None of this is an adapter yet. The guide and the source disagree on two tool names, so an adapter must tell the agent to use the names that its session lists.

| A skill says | Grok Build | Basis |
| --- | --- | --- |
| `Task` | `spawn_subagent` with `prompt` and `description`, in the guide. The source names the same tool `task`, and accepts `Task` and `spawn_subagent` as other spellings. | docs, source |
| `subagent_type: generalPurpose` | Omit `subagent_type`. The default is `general-purpose`, and the model cannot pick a built-in type by name. | docs |
| `poteto-agent`, `comment-sicko` | `subagent_type: "pstack:poteto-agent"`. The field lists plugin, project, and user subagents. | docs |
| `run_in_background: true` | The same field, on by default. Read the result with `get_command_or_subagent_output`, in the guide. The source names that tool `get_task_output`, beside `wait_tasks` and `kill_task`. | docs, source |
| `resume` | `resume_from` with the id of a finished subagent. `send_subagent_message` reaches a running one, and it is off by default. | docs |
| `environment: "cloud"` | `isolation: "worktree"`. | docs |
| `AskQuestion` | `ask_user_question`. | source |
| The todolist | `todo_write`. | source |
| A model for a role | The subagent tool has a `model` argument, and its description lists the models. Without it, a subagent inherits the parent's model. | docs |
| An always-applied rule | `AGENTS.md`, or a `*.md` file in `.grok/rules/`. `~/.grok/rules/` applies to every project. | docs |
| Transcripts | `~/.grok/sessions/<encoded-cwd>/<session-id>/`. | docs |
| Skill folders | `.grok/skills/` and `~/.grok/skills/`. | docs |

One limit already stands out. Only the top-level session can spawn, so a subagent cannot spawn its own (docs).

Not collected yet: the list of model names, and which tool set a session gets. The source holds three tool sets, named `grok_build`, `codex`, and `opencode` (source). Nobody has checked when Grok Build uses each.

## Done

- [`.grok-plugin/marketplace.json`](../../.grok-plugin/marketplace.json), so that Grok Build accepts this repository as a marketplace.

## Plan

In order. Step 1 is done, and every other step is open.

1. **Choose the marketplace route.** Done. The route is a file of Grok Build's own with a URL source. The other routes were a URL source in the Claude file, a generated copy in a subfolder, and the direct install alone.
2. **Write `docs/harness/grok-build.md`.** Use the rows of the Claude Code adapter. Start from the table above. Collect the missing names from the source, which is public as Codex's is, and check them in a live session.
3. **Name Grok Build in the Harness section of poteto-mode.** The subagent, question, transcript, skill-folder, and model-settings lines each list harnesses, and none lists Grok Build. The skill-folder lines in `automate-me` and `create-verification-skill` name no Grok folder either. Grok Build also reads `.agents/skills/`, so those lines may already be enough.
4. **Check `agents/poteto-agent.md`.** This mirror drops the `model:` line completely (matching `backnotprop/pstack` commit `43ce07f`) so Antigravity loads it cleanly and Claude Code preserves `CLAUDE_CODE_SUBAGENT_MODEL`. Grok Build registers `pstack:poteto-agent`, and nobody has spawned it yet (untested).
5. **Check a slug rule in `setup-pstack`.** For a settings file from an older setup, its step 2 treats a `grok-*` slug as a retired default and replaces it. Grok Build's own model names start with `grok-`, such as `grok-4.6` (docs). A file that the current skill writes is not affected.
6. **Pick a home for the model rule.** `~/.grok/rules/` loads in every project, as `~/.claude/rules/` does in Claude Code and `~/.gemini/config/rules/` does in Antigravity. Today `setup-pstack` writes `~/.agents/pstack-models.md` for Grok Build.
7. **Run a live turn.** It needs a login.
8. **Add the install line to `README.md`.** Only after the adapter exists, so that "supported" stays true.
9. **Consider a `plugin-index.json`.** Beside the marketplace file, it lets Grok Build's marketplace browser show a plugin's skills and subagents before an install (docs). xAI's official marketplace has one (docs).

## Sources

| Source | Used for | Opened |
| --- | --- | --- |
| [xai-org/grok-build](https://github.com/xai-org/grok-build) | The harness, with public source. The guide was read, and a few tool files under `crates/codegen/xai-grok-tools/src/implementations/`. The guide is in `crates/codegen/xai-grok-pager/docs/`: `user-guide/08-skills.md`, `09-plugins.md`, `12-project-rules.md`, `14-headless-mode.md`, `16-subagents.md`, `17-sessions.md`, `05-configuration.md`, and `tutorial/01-coming-from-another-tool.md`. | Yes, at `2bdd1d6`. |
| [xai-org/plugin-marketplace](https://github.com/xai-org/plugin-marketplace) | xAI's official marketplace: its layout and its catalog format. | Yes, at `8020539`. |
| [`@xai-official/grok` on npm](https://www.npmjs.com/package/@xai-official/grok) | The CLI that ran the probes (`1.0.106` and `2.0.21`, `public 1.0.112`). | Yes, ran on 2026-12-12 and 2026-12-22. |
| Grok Build docs snapshot (`docs.x.ai/build/features/hooks.md`, `skills-plugins-marketplaces.md`) | Passive `SessionStart` semantics, plugin hooks discovery, `--trust` behavior. | Yes, local snapshot on 2026-12-22. |
| [vercel-labs/skills, `docs/agents.md`](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) | The `--agent grok` folders. | Yes, at `d6a9216`. |
| [xai-org/grok-build-plugin-cc](https://github.com/xai-org/grok-build-plugin-cc) | A Claude Code plugin that hands work to Grok Build. | No. Listed in the organization. |
| [x.ai/cli](https://x.ai/cli) | The product page. | No. The `grok-build` README names it. |
