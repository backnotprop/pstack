# OpenAI: Codex and ChatGPT

Read [the blueprint](./README.md) first for the words and the basis labels.

Checked on 2026-12-12 with Codex CLI 0.177.1 in a throwaway `CODEX_HOME`, and with openai/codex read at commits `17d448d`, `68a2a73`, and `90404df`. No signed-in session was available, so no line here covers a live model turn. Nothing was run in the desktop app.

## Surfaces

| Surface | Harness | How pstack arrives | State | Basis |
| --- | --- | --- | --- | --- |
| Codex CLI | Codex | The `pstack` marketplace, or the `skills` CLI. | Installs. All 60 skills load. | ran |
| ChatGPT desktop app, in Codex and in Work | Codex | The same marketplace. It shows as a source in the Plugins Directory. | Not run. | docs |
| Codex IDE extension | Codex | The `skills` CLI only. The extension does not load plugins. | Not run. | docs |
| Codex Cloud, and ChatGPT on the web and on mobile | Codex | Plugins from the public directory or from the workspace only. A plugin that is installed on one computer does not reach them. | Out of reach today. | docs |

In Codex a user types a skill as `$pstack:<name>`. In ChatGPT Work a user types `@` and picks it (docs).

## Install, update, remove

| Step | Command | Basis |
| --- | --- | --- |
| Add the marketplace | `codex plugin marketplace add netbrah/pstack` | ran |
| Install | `codex plugin add pstack@pstack` | ran |
| Update | `codex plugin marketplace upgrade pstack` | ran |
| Remove | `codex plugin remove pstack@pstack` | ran |
| Standalone skills | `npx skills add netbrah/pstack` | ran, from a local checkout |

The plugin lands in `~/.codex/plugins/cache/pstack/pstack/<version>/`, and the version folder was `0.15.51` (ran). OpenAI's guide says that a local plugin lands in a folder named `local`, so read the folder name from disk.

## What Codex reads and loads

| Part of pstack | What Codex does with it | Basis |
| --- | --- | --- |
| `.agents/plugins/marketplace.json` | Reads it as the marketplace `pstack`, with a title, a policy, and a category. | ran |
| `.claude-plugin/marketplace.json` | Skips it, because the native file comes first. | source |
| Root `plugin.json` | Reads it as the manifest, and takes skills from `./skills`. | ran, source |
| `.codex-plugin/plugin.json` | Applies its `interface` block and its onboarding skill on top of the root manifest. | ran, source |
| `skills/` | Loads all 60 as `pstack:<name>`. | ran |
| `skills/<name>/agents/openai.yaml` | Keeps the 59 marked skills out of the model's skill list. The user still runs them by name. | ran |
| `disable-model-invocation` in `SKILL.md` | Ignores it. | repo |
| `agents/` | Ignores it. Codex takes subagent types only from its own `agents` folders. See [custom agents](#custom-agents). | ran, docs |
| `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json` | Skips them, because the root manifest wins. | source |
| `docs/`, `README.md` | Copies them with the plugin, so the adapter is on disk. | ran |

## What Codex shows

`codex app-server` is the interface that Codex gives its client applications. Its `plugin/list` and `plugin/read` calls returned these values before and after the native files (ran).

| Field | Before | Now |
| --- | --- | --- |
| Marketplace title | None | `pstack` |
| Category | `development`, from the Claude marketplace entry | `Developer Tools` |
| Short description | The full description | "rigorous agent workflows you can parallelize with confidence" |
| Long description | The description in the root manifest | The same text |
| Developer | Lauren Tan, from `author` in the root manifest | The same name |
| Website | Cursor's repository, from `homepage` in the root manifest | This repository |
| Logo | None | `assets/logo.png` |
| Onboarding skill | None | `pstack:setup-pstack` |
| Policy | `AVAILABLE` and `ON_INSTALL`, by default | The same, stated in the file |
| Skills | 60, with 59 kept out of the model's list | The same |

The terminal UI shows the short description in a list row and cuts off a long one (source). It does not show the logo (source). Nobody has looked at the result in the desktop app.

## Runtime

The adapter is [`docs/harness/codex.md`](../harness/codex.md). Four facts shape it:

- Codex has two sets of subagent tools. Its bundled model catalog assigns one set to each model. Most current models get the set with `followup_task`, and `gpt-5.6-luna` gets the set with `send_input` (ran).
- A subagent shares its parent's folder, sandbox, and approvals (docs).
- Codex spawns a subagent, and overrides a model or an effort, only when the user, `AGENTS.md`, or a skill asks (ran, docs).
- The sandbox keeps `.git/`, `.agents/`, and `.codex/` read-only inside the workspace (source).

## Done

- [`docs/harness/codex.md`](../harness/codex.md), with a pointer from the Harness section of poteto-mode.
- `skills/<name>/agents/openai.yaml` for each explicit-only skill, written by `mirror-assets/codex-policy.py`.
- The install and update lines in `README.md`.
- [`.agents/plugins/marketplace.json`](../../.agents/plugins/marketplace.json), the native marketplace file.
- [`.codex-plugin/plugin.json`](../../.codex-plugin/plugin.json), with the presentation metadata and the onboarding skill.

## The native files

### The marketplace file

Codex looks for `.agents/plugins/marketplace.json` before the Claude file (source). OpenAI's own specification of the file asks every entry for a policy and a category (docs).

| Part | Value | Why |
| --- | --- | --- |
| `name` | `pstack` | The same as in the Claude file, so the plugin stays `pstack@pstack`. |
| `interface.displayName` | `pstack` | The marketplace title. |
| `source` | `{"source": "local", "path": "./"}` | Codex resolves `./` to the marketplace root (source). A branch and a local checkout each installed their own copy (ran). |
| `policy` | `AVAILABLE` and `ON_INSTALL` | The defaults that Codex applied before (ran). |
| `category` | `Developer Tools` | OpenAI's curated marketplace files 27 of its 65 plugins under that name (docs). A category in a marketplace entry wins over the one in a manifest (source). |

An install that was made through the Claude file moved to this file on `codex plugin marketplace upgrade pstack`. It stayed installed and enabled (ran).

Codex no longer reads the Claude file, so a mistake in the native file breaks the Codex install. Codex has no command that validates a plugin. After a change to this file, [install the branch](./packaging.md#install-a-branch) once.

### The metadata file

OpenAI-only fields can live in two places. This mirror uses the second.

| Place | For it | Against it |
| --- | --- | --- |
| `extensions.com.openai` in the root `plugin.json` | OpenAI's guide names it as the home for these fields. With a root manifest, a plugin hook works only from there (source). | The root manifest is Cursor's file, so every sync merges around the block. Claude Code's and Grok Build's validators passed with the block in place (ran). Antigravity is untested. |
| `.codex-plugin/plugin.json` | The mirror owns the file, so no sync touches it. Every plugin folder in OpenAI's curated repository uses this file as its manifest (docs). | OpenAI's guide calls it a compatibility fallback. |

Codex does not merge the two. When the inline block exists, Codex ignores the file (ran).

From the file, Codex takes the `interface` block, the apps, and the onboarding skill, and nothing else (source). Its `interface` block replaces the whole one that Codex builds from the root manifest (source). So the file restates what the root manifest already says:

| Field | Value | Why |
| --- | --- | --- |
| `displayName` | `pstack` | The plugin name. |
| `shortDescription` | The last sentence of `description` in the root manifest. | A list row shows this field. |
| `longDescription` | `description` in the root manifest, word for word. | Codex would otherwise drop it from the `interface` block. |
| `developerName` | `author.name` in the root manifest. | The same. |
| `category` | `Developer Tools` | The value in the marketplace entry. |
| `websiteURL` | This repository. | Its README has the Codex install lines and links the adapter. Before, Codex took Cursor's repository from `homepage`. |
| `logo` | `./assets/logo.png` | The logo that Cursor's manifest already names. |

When a sync changes `description` or `author` in the root manifest, change the copies in this file. [`MIRROR.md`](../../MIRROR.md) has the step.

### The onboarding skill

OpenAI's guide lets a plugin name one skill that runs when the user starts setup after install (docs). The metadata file names `setup-pstack`, under `extensions["com.openai"].onboardingSkill`. A top-level `onboardingSkill` in that file did nothing (ran).

- **Why this skill.** The first step in pstack's README is `/setup-pstack` (repo). It is also the one pstack skill that the model may start by itself.
- **Cost.** A new user meets the model questions first.
- **Tested.** Codex reports `pstack:setup-pstack` as the onboarding skill (ran). Nobody has run the setup step in the desktop app. None of the 64 manifests in OpenAI's curated repository names an onboarding skill, so there is no example to compare with (docs).

## Options not taken

This is everything else considered so far for a Codex-native pstack. Each option says what it adds, what it costs, and how far anyone tested it.

| Option | Adds | State |
| --- | --- | --- |
| [Default prompts](#default-prompts) | Starter prompts on the plugin's page. | Left out. A prompt in plain words starts no pstack workflow. |
| [The rest of the plugin card](#the-rest-of-the-plugin-card) | Capability labels, a brand color, a composer icon, screenshots. | Left out. No asset, or no stated meaning. |
| [A Codex-only policy](#a-codex-only-policy) | pstack hidden outside Codex. | Not taken. |
| [Custom agents](#custom-agents) | `poteto-agent` and `comment-sicko` as real subagent types. | The mechanism ran. No files written. |
| [A hook that loads the adapter](#a-hook-that-loads-the-adapter) | The adapter in every session, not only through poteto-mode. | Untested. |
| [A pointer line in every skill](#a-pointer-line-in-every-skill) | The same, by a generated copy of the skills. | Untested. |
| [Skill presentation](#skill-presentation) | A display name and a default prompt for each skill. | Ran on one skill. |
| [An `AGENTS.md` block](#an-agentsmd-block) | A second road to the adapter. | Untested. |
| [Subagent settings](#subagent-settings) | Larger fan-outs, and a default effort. | docs |
| [Effort for default roles](#effort-for-default-roles) | A cheaper default. | A judgment call. |
| [Wider distribution](#wider-distribution) | The public directory, a workspace, other marketplaces. | Not ours, or unknown. |

### Default prompts

`interface.defaultPrompt` holds up to three starter prompts, each capped at 128 characters (docs). All 64 manifests in OpenAI's curated repository set it (docs).

- **Adds.** One click from the plugin's page to a first task.
- **Costs.** 59 of the 60 skills are explicit-only, so a prompt in plain words starts none of them. The model sees only `pstack:setup-pstack`, and onboarding already covers that skill. A useful prompt would have to carry a mention, such as `$pstack:poteto-mode`. The terminal UI turns a typed `$name` into a mention itself (source). Nobody could check whether the desktop app does the same for a starter prompt.
- **Tested.** `codex debug prompt-input` with `$pstack:how` in the prompt text added no skill to the model's input (ran). That command does not pass through the composer. One curated plugin starts each of its prompts with its own mention, `@Zotero`, and no curated prompt names a skill with `$` (docs).

### The rest of the plugin card

| Field | Why it is left out |
| --- | --- |
| `capabilities` | Free text. OpenAI's plugins use `Interactive`, `Read`, and `Write`, and nothing that was opened says what each one means. |
| `brandColor` | pstack has no brand color. |
| `composerIcon` | The repository has no small icon. 21 of OpenAI's curated plugins reuse their logo (docs). pstack's logo is a detailed drawing, made for a larger size. |
| `screenshots` | None exist. |
| `privacyPolicyURL`, `termsOfServiceURL` | pstack runs no service. |

### A Codex-only policy

`policy.products` limits a marketplace entry to named products (source). OpenAI's curated marketplace sets `["CODEX"]` on 15 of its 65 entries. One of them is `superpowers`, a skills-only workflow plugin like pstack (docs).

- **Adds.** pstack would show only in Codex, where its subagent and git steps make sense.
- **Costs.** pstack would disappear from ChatGPT Work, where the marketplace can show today (docs). OpenAI's specification says to omit the field unless someone asks for product gating (docs).
- **Tested.** No. Codex checks the field when it lists and installs a plugin (source).

### Custom agents

Codex registers a subagent type from a TOML file in `~/.codex/agents/` or `.codex/agents/`. The file needs `name`, `description`, and `developer_instructions`, and can set `model` and `model_reasoning_effort` (docs). No plugin file does the same.

- **Adds.** `spawn_agent` gains an `agent_type` field that lists the name. A file named `poteto-agent` appeared there (ran). The adapter already passes `agent_type` when the session lists the name.
- **Costs.** The user copies the files, or `setup-pstack` learns to. Each subagent prompt then exists in three places: `agents/`, `skills/no-comments/references/`, and the TOML file. That needs a generator like `mirror-assets/codex-policy.py`.
- **Tested.** Only the mechanism. No TOML file for pstack exists.

### A hook that loads the adapter

Today a skill reaches the adapter only through poteto-mode. A `SessionStart` hook in `hooks/hooks.json` could print one line that tells the model to read the adapter.

- **Adds.** The adapter in every Codex session that has pstack enabled.
- **Costs.** Codex skips a plugin's hooks until the user reviews and trusts them (docs). OpenAI's guide supports hooks only for plugins that are installed by hand in Codex desktop, and a plugin with hooks is not eligible for the public directory (docs). For a root `plugin.json`, Codex takes hooks from the inline `extensions.com.openai` block and not from the `.codex-plugin` file (source). Grok Build also reads `hooks/hooks.json` from a plugin (docs), and Claude Code has plugin hooks too, so the hook must do nothing outside Codex.
- **Tested.** No.

### A pointer line in every skill

Cursor solves the same problem for Claude Code with a generated copy of pstack. Its script adds a line to each skill that uses Cursor names: read the adapter once per session. See [Cursor](./cursor.md).

- **Adds.** Every skill points to its adapter, in every harness that gets a generated copy. A generated copy also moves the plugin out of the marketplace root, and Grok Build's marketplace accepted a plugin there (ran). See [Packaging](./packaging.md#one-marketplace-file-for-each-harness).
- **Costs.** A generator, a check that fails when the copy is stale, and a second tree of skills in the repository for each harness.
- **Tested.** No.

### Skill presentation

A skill's `agents/openai.yaml` can also hold an `interface` block with `display_name`, `short_description`, `icon_small`, `icon_large`, `brand_color`, and `default_prompt` (source). Its `policy` can also limit a skill to a product with `products` (source).

- **Adds.** A display name and a default prompt for each skill in Codex's skill list.
- **Costs.** `mirror-assets/codex-policy.py` writes those files and marks them "Do not edit". The script must write the new block too, and it needs a source for 60 display names.
- **Tested.** On one skill. Codex returned the interface, and the skill stayed explicit-only (ran).

### An `AGENTS.md` block

A user can add a few lines to `~/.codex/AGENTS.md`: read the Codex adapter before a pstack skill, and pstack skills may spawn subagents.

- **Adds.** A road to the adapter that does not pass through poteto-mode. An explicit grant for the subagents that Codex otherwise refuses to spawn.
- **Costs.** The user does it by hand, or `setup-pstack` offers to.
- **Tested.** No.

### Subagent settings

Codex has its own settings for subagents under `[agents]` in `~/.codex/config.toml` (docs):

- `agents.max_concurrent_threads_per_session` caps how many subagents run at once. A default session stated four agents, the parent included (ran). `swarm` and `arena` batch above the cap, as the adapter says.
- `agents.default_subagent_model` and `agents.default_subagent_reasoning_effort` set one default for every subagent. pstack's settings file sets a model for each role instead.

The option is one sentence for Codex users in `README.md` about the first setting. Nothing else in the repository changes.

### Effort for default roles

With no settings file, the adapter keeps the level of each default slug. A subagent then runs on the session model at `xhigh` for most roles. That matches the Harness section of poteto-mode. It can cost far more than the session's own effort, which defaults to `low` for several models in Codex's catalog (ran). The other choice is to inherit the session's effort. The decision is open.

### Wider distribution

- **The public Plugins Directory.** OpenAI lists public plugins once for ChatGPT and Codex, after a review (docs). That step belongs to pstack's author, not to a mirror.
- **A workspace.** An admin can publish a local plugin to a workspace, or import a marketplace from GitHub (docs). Nobody checked whether that import accepts the Claude-format marketplace file.
- **Another marketplace.** Any marketplace can list pstack with the source `{"source": "url", "url": "https://github.com/netbrah/pstack.git"}`. Codex installed pstack from such an entry (ran).
- **Nothing to do.** MCP servers, apps, plugin templates, and the MCP UI extensions all need an MCP server. pstack has none.

## Open questions

- Does a live turn follow the adapter in both tool sets? It needs a signed-in Codex.
- Does the ChatGPT desktop app show a marketplace that the CLI added? OpenAI's guide implies it.
- Does the desktop app show the title, the category, and the logo as `plugin/read` returns them?
- Does the setup step after install run `setup-pstack`, and does that read well as a first step?
- Do pstack skills work in ChatGPT Work, where the tools can differ from Codex?
- Which marketplace files does the workspace import accept?

## Sources

| Source | Used for | Opened |
| --- | --- | --- |
| [openai/codex](https://github.com/openai/codex) | Tool schemas, manifest and marketplace discovery, the metadata file, skill metadata, sandbox paths. | Yes, at `17d448d`, `68a2a73`, and `90404df`. |
| [openai/plugins](https://github.com/openai/plugins) | OpenAI's curated marketplace and its plugins. Its `plugin-creator` skill holds a specification of both files, in `.agents/skills/plugin-creator/references/plugin-json-spec.md`. | Yes, at `31d70cc`. |
| [Package your plugin](https://developers.openai.com/plugins/build/plugins) | Manifests, marketplaces, the OpenAI extension, onboarding, hooks. | A copy of the page, read on 2026-12-11. |
| [Plugins](https://learn.chatgpt.com/docs/plugins) | Which surface loads plugins. | A copy of the page. |
| [Build plugins](https://learn.chatgpt.com/docs/build-plugins) | The `@` mention in ChatGPT. | A copy of the page. |
| [Plugin Extensions](https://developers.openai.com/plugins/build/extensions) | The MCP UI extensions, which pstack does not use. | A copy of the page. |
| Subagents, on learn.chatgpt.com | Custom agents, `[agents]` settings, when Codex delegates. | A copy of the page. Its address was not recorded. |
| [Submit plugins](https://developers.openai.com/plugins/deploy/submission) | The public directory. | No. "Package your plugin" names it. |
| [Import and sync plugins from GitHub](https://learn.chatgpt.com/docs/enterprise/plugin-management) | The workspace import. | No. "Build plugins" names it. |

The OpenAI sites were not reachable from the machine that ran the checks, so the pages above were read from copies.
