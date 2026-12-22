# Platform support blueprint

pstack was written for Cursor. This mirror makes it run in other harnesses. These pages map where pstack runs, how it gets there, which file makes each part work, and what is still open.

These pages are for maintainers. An agent that runs a pstack skill reads an adapter in [`docs/harness/`](../harness/), not these pages.

| Page | Holds |
| --- | --- |
| This page | The words, the layers, the state of each provider, and how to add a provider. |
| [Packaging](./packaging.md) | Every packaging file in this repository, and which harness reads it. |
| [Cursor](./cursor.md) | The origin: what Cursor ships, and what only Cursor has. |
| [Anthropic](./anthropic.md) | Claude Code, the Claude desktop app, and claude.ai. |
| [OpenAI](./openai.md) | Codex and ChatGPT, with every Codex-native option, taken or not. |
| [Google](./google.md) | Antigravity. |
| [xAI](./xai.md) | Grok Build. A marketplace file, and no adapter yet. The first probe and the plan. |

Pi and OpenCode have no page. They take the `skills` CLI channel only, and their mappings sit in the Harness section of [`skills/poteto-mode/SKILL.md`](../../skills/poteto-mode/SKILL.md).

## How far to trust a line

Every claim names its basis, in a Basis column or in the sentence. Every provider page starts with the date and the tool versions behind its `ran` lines. It ends with a Sources table: the provider's official repositories and pages, and whether someone opened each one.

| Basis | Meaning |
| --- | --- |
| ran | Someone ran it and saw the result. |
| source | Read in the provider's open source code. |
| docs | Stated by the provider's own documentation or repository text. |
| repo | Stated by a file in this repository, and not checked again. |
| untested | Expected from the lines around it. Nobody has run it. |

## Words

The providers use different words for one thing, and sometimes one word for different things. These pages use the left column.

| Word | Meaning here | Other names |
| --- | --- | --- |
| Provider | The company behind a harness. | "Vendor" in Grok Build's guide. |
| Harness | The agent runtime. It owns the tool schema that the model sees. | "Client" in the Agent Plugins specification. "Agent" in the `skills` CLI. |
| Surface | A product that puts a harness in front of a user, such as a CLI, a desktop app, an IDE extension, or a web app. | Grok Build's guide says "vendor surface" for one component type of another harness. |
| Component | One kind of thing that a plugin carries: skills, subagent definitions, rules, hooks, MCP servers, commands. | |
| Plugin | A folder that a harness installs as one unit. | |
| Manifest | The file that names a plugin. | |
| Marketplace | A catalog file that lists plugins, and the repository that holds it. | Grok Build calls the file the "index". Its "catalog" is a second, optional file for display. |
| Directory | A public catalog that a provider hosts. | |
| Standalone skills | Skill folders that the `skills` CLI copies into a harness, with no plugin. | |
| Adapter | A page in `docs/harness/` that maps the Cursor names in pstack skills to one harness. | |
| Client extension | Provider-only data in the portable manifest, under `extensions.<namespace>`, such as `extensions.com.openai` in root `plugin.json`. | |

## Five questions place any setup

1. **Provider.** Which company?
2. **Surface.** Which product does the user open?
3. **Harness.** Which runtime sits behind that surface? One harness can sit behind several surfaces, and its tools can differ between them.
4. **Channel.** How does pstack arrive? The three channels are a marketplace, a direct plugin install, and the `skills` CLI.
5. **Package.** What arrives? A plugin install brings the plugin folder, which is this whole repository. The `skills` CLI brings skill folders only, so `docs/` and `agents/` stay behind.

Two results follow. The harness loads some components from the package and ignores the rest. The adapter for that harness translates what the skills say.

## The providers at a glance

Each cell has its basis on the provider's page.

| | Cursor | Anthropic | OpenAI | Google | xAI |
| --- | --- | --- | --- | --- | --- |
| Harness | Cursor's agent | Claude Code | Codex | Antigravity | Grok Build |
| Surfaces | Cursor | Terminal, desktop app, claude.ai | Codex CLI, ChatGPT desktop app, IDE extension | Antigravity CLI, App, IDE | `grok` terminal app |
| Marketplace file it reads | `.cursor-plugin/marketplace.json` | `.claude-plugin/marketplace.json` | `.agents/plugins/marketplace.json`, then `.claude-plugin/marketplace.json` | None | `.grok-plugin/marketplace.json`, then `.claude-plugin/marketplace.json` |
| Marketplace file pstack ships | None. Cursor's own repository lists pstack. | `.claude-plugin/marketplace.json` | `.agents/plugins/marketplace.json` | None | `.grok-plugin/marketplace.json` |
| Manifest it reads | `.cursor-plugin/plugin.json` | `.claude-plugin/plugin.json` | Root `plugin.json` (with `extensions.com.openai`) | `.antigravity-plugin/plugin.json` (shadows root `plugin.json`) | Root `plugin.json` |
| Loads from pstack | Everything | Skills, both subagents, `SessionStart` hook | Skills, `SessionStart` hook (after user trusts it) | Skills, both subagents, `SessionStart` hook | Skills, both subagents |
| `SessionStart` hook | None (`hooks/hooks.json` omitted) | `hooks/claude-hooks.json` | `hooks/codex-hooks.json` | `hooks.json` | None (passive event, stdout ignored) |
| A skill is typed as | `/name` | `/pstack:name` | `$pstack:name` | `/pstack:name` (CLI `ran`; docs also mention `/name`) | `/name` |
| Explicit-only skills | Frontmatter | Frontmatter | `agents/openai.yaml` | Frontmatter | Frontmatter |
| Adapter | Not needed | `claude-code.md`, `claude-cowork.md` | `codex.md` | `antigravity.md` | None yet |
| State | Native | Validates (`--strict`), installs, live CLI turns verified (via shim). | Installs, hook loads, live CLI turns verified (via shim). | Validates (0 errors), installs, live CLI turns verified (`agy -p`). | Validates, installs, loads. No adapter. `SessionStart` is passive. |

## Official sources at a glance

This is the short form. Each provider page ends with its full Sources table, which also says what was opened. The shared formats and their repositories are on the [Packaging](./packaging.md#shared-formats) page.

| Provider | Where the harness comes from | The provider's own marketplace |
| --- | --- | --- |
| Cursor | The Cursor app. | [cursor/plugins](https://github.com/cursor/plugins), which also holds pstack. |
| Anthropic | [`@anthropic-ai/claude-code` on npm](https://www.npmjs.com/package/@anthropic-ai/claude-code). | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) and [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins). |
| OpenAI | [openai/codex](https://github.com/openai/codex), with public source. | [openai/plugins](https://github.com/openai/plugins). |
| Google | The `agy` CLI. No public repository was found. | None found. |
| xAI | [xai-org/grok-build](https://github.com/xai-org/grok-build), with public source. | [xai-org/plugin-marketplace](https://github.com/xai-org/plugin-marketplace). |

## The same instruction in each harness

pstack skills speak in Cursor's names. This table shows a few of them, to make the pattern visible. The adapters hold the full mapping and are the source for it. The Grok Build column comes from its user guide and its source, because no adapter exists yet.

| A skill says | Claude Code | Codex | Antigravity | Grok Build |
| --- | --- | --- | --- | --- |
| `Task` | `Agent` | `spawn_agent` | `invoke_subagent` | `spawn_subagent`, or `task` in its source |
| `AskQuestion` | `AskUserQuestion` | `request_user_input` | `ask_question` | `ask_user_question` |
| The todolist | `TodoWrite` | `update_plan` | `update_steps` when offered, else reply checklist | `todo_write` |
| `subagent_type: generalPurpose` | `general-purpose` | Omit `agent_type` | `TypeName: "self"` | Omit `subagent_type` |
| `run_in_background: true` | Omit | Omit, then collect with `wait_agent` | Omit | `run_in_background`, on by default |
| `environment: "cloud"` | `isolation: "worktree"` | A git worktree that the worker makes | `Workspace: "branch"` | `isolation: "worktree"` |
| An always-applied rule | `CLAUDE.md` | `AGENTS.md` | `AGENTS.md`, `GEMINI.md`, or `~/.gemini/config/rules/*.md` (`trigger: always_on`) | `AGENTS.md` or `.grok/rules/` |
| `poteto-agent` | `pstack:poteto-agent` | Not registered. The message carries the role. | `TypeName: "self"` for write and shell tasks (`agents/poteto-agent.md` loads cleanly after dropping `model:`, but custom agents omitting `tools:` are read-only) | `pstack:poteto-agent` |

## Open across providers

- No check guards the adapters. Cursor's generator fails its build when a skill uses a Cursor name that its Claude Code adapter lacks. The same check passed by hand on `codex.md` and `antigravity.md`. It is not in this repository.
- Plugin installs in Antigravity, Claude Code, and Codex now load poteto-mode and the active adapter automatically via `SessionStart` hooks. Standalone `skills` CLI installs and Grok Build still reach an adapter only through poteto-mode or direct file reads. Cursor's generated Claude Code tree adds a pointer line to every skill that uses Cursor names. This mirror ships the skills as they are.
- Five mirror files repeat the plugin's name and four repeat its description, alongside `extensions.com.openai.interface` in root `plugin.json`: `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`, `.grok-plugin/marketplace.json`, `.claude-plugin/plugin.json`, and `.antigravity-plugin/plugin.json`. A sync keeps them in step by hand, and so does the mirror revision in `.claude-plugin/plugin.json`. `mirror-assets/packaging-check.py` and `mirror-assets/test-session-start.mjs` verify those invariants, but nothing runs them automatically because the repository has no CI.
- Live headless CLI turns ran in Antigravity (`agy -p`, signed in on `gemini-4-neon-high`) and in Claude Code (`claude -p`) and Codex (`codex exec`) through the local `grok-4.7` shims (`ran`). Live turns in Grok Build, first-party signed-in Claude Code and Codex accounts, and all desktop apps and web surfaces remain untested.

## Add a provider

1. Find the official sources: the harness's repository, its documentation, and its CLI package. Record them on a new provider page before anything else.
2. Set a throwaway home directory, then install the CLI. Some installers write to the home directory. A probe writes nothing outside its own folders, and it passes settings in the environment of one command, not in a global file.
3. Probe the plugin channel. Validate the repository, add it as a marketplace, install the plugin, and list what loaded. Count the skills and the subagents. Check that explicit-only skills stay out of the model's list. When the harness refuses a file that another harness reads, give it a file of its own, as [Grok Build has](./packaging.md#one-marketplace-file-for-each-harness).
4. Probe the `skills` CLI channel. Note where the skill folders land.
5. Collect the runtime names: the subagent tool and its fields, the question tool, the todo tool, the rules file, the model names, and where transcripts live.
6. Write `docs/harness/<harness>.md` with the rows of [`docs/harness/claude-code.md`](../harness/claude-code.md). Check that every Cursor name that a skill uses has a row.
7. Point to the adapter from the Harness section of `skills/poteto-mode/SKILL.md`. Add the install lines to `README.md`. List the new files in `MIRROR.md`.
8. Fill in the provider page, and add the provider to the tables on this page.
9. Say what was not run.

## Rules for these pages

- One home for each fact. Runtime mappings live in the adapters. Packaging, surfaces, options, and sources live here. Link across, and do not copy.
- Every claim has a basis. A page that gains a `ran` line also updates its date and versions.
- A link goes in a Sources table only after someone opened it. A link that an official page names, but that nobody opened, says which page named it.
- An option that is not taken stays on its provider page with its cost, until someone takes it or drops it.
