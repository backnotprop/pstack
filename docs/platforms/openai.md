# OpenAI: Codex and ChatGPT

Read [the blueprint](./README.md) first for the words and the basis labels.

Checked on 2026-12-22 with Codex CLI 0.175.0 in isolated throwaway `CODEX_HOME` directories (live model turns routed through `codex-xai-shim` on `grok-4.7`), building on earlier 2026-12-12 checks with Codex CLI 0.177.1 and openai/codex read at commits `17d448d`, `68a2a73`, and `90404df`. Plugin install, `codex app-server` metadata inspection, hook loading, and live `codex exec` turns (work-gated `SessionStart`, dual opt-outs, `exec resume --last` non-duplication, `$pstack:setup-pstack`, `$pstack:poteto-mode` idempotency, interactive `followup_task` batched fan-out with zero child `SessionStart` firings, and untrusted degradation keeping all 60 skills loaded) all ran (ran). Nothing was run in the desktop app or on the `send_input` tool set in a live turn.

## Surfaces

| Surface | Harness | How pstack arrives | State | Basis |
| --- | --- | --- | --- | --- |
| Codex CLI | Codex | The `pstack` marketplace, or the `skills` CLI. | Installs. All 60 skills and the `SessionStart` hook load. | ran |
| ChatGPT desktop app, in Codex and in Work | Codex | The same marketplace. It shows as a source in the Plugins Directory. | Not run. | docs |
| Codex IDE extension | Codex | The `skills` CLI only. The extension does not load plugins. | Not run. | docs |
| Codex Cloud, and ChatGPT on the web and on mobile | Codex | Plugins from the public directory or from the workspace only. A plugin installed on one computer does not reach them, and hooks do not run in cloud orchestration. | Out of reach today. | docs |

In Codex a user types a skill as `$pstack:<name>`. In ChatGPT Work a user types `@` and picks it (docs).

## Install, update, remove

| Step | Command | Basis |
| --- | --- | --- |
| Add the marketplace | `codex plugin marketplace add netbrah/pstack` | ran |
| Install | `codex plugin add pstack@pstack` | ran |
| Trust the hook (once) | `/hooks` in Codex CLI, **Settings > Hooks** in the desktop app, or `--dangerously-bypass-hook-trust` for vetted automation | docs, ran |
| Update | `codex plugin marketplace upgrade pstack` | ran |
| Remove | `codex plugin remove pstack@pstack` | ran |
| Standalone skills | `npx skills add netbrah/pstack` | ran, from a local checkout |

The plugin lands in `~/.codex/plugins/cache/pstack/pstack/<version>/`, and the version folder was `0.15.51` (ran). OpenAI's guide says that a local plugin lands in a folder named `local`, so read the folder name from disk.

## What Codex reads and loads

| Part of pstack | What Codex does with it | Basis |
| --- | --- | --- |
| `.agents/plugins/marketplace.json` | Reads it as the marketplace `pstack`, with a title, a policy, and a category. | ran |
| `.claude-plugin/marketplace.json` | Skips it, because the native file comes first. | source |
| Root `plugin.json` | Reads it as the manifest, takes skills from `./skills`, and loads `interface`, `onboardingSkill`, and `hooks` (`./hooks/codex-hooks.json`) from `extensions.com.openai`. | ran, source |
| `hooks/codex-hooks.json`, `scripts/session-start.mjs` | Loads 1 `SessionStart` hook (`source: "plugin"`, `trustStatus: "untrusted"` until trusted). All 60 skills still load and run cleanly while the hook is untrusted. | ran |
| `skills/` | Loads all 60 as `pstack:<name>`. | ran |
| `skills/<name>/agents/openai.yaml` | Keeps the 45 marked explicit-only skills out of the model's skill list, while exposing the 15 model-invocable skills. The user still runs any skill by name. | ran |
| `disable-model-invocation` in `SKILL.md` | Ignores it. | repo |
| `agents/` | Ignores it (this mirror also drops the `model:` line from `agents/poteto-agent.md`). Codex takes subagent types only from its own `agents` folders. See [custom agents](#custom-agents). | ran, docs |
| Root `hooks.json`, `hooks/claude-hooks.json`, `.antigravity-plugin/plugin.json`, `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json` | Ignores them with zero warnings or errors. | ran, source |
| `docs/`, `README.md`, `scripts/` | Copies them with the plugin, so the adapter and hook script are on disk. | ran |

## What Codex shows

`codex app-server` is the interface that Codex gives its client applications. Its `plugin/list`, `plugin/read`, and `hooks/list` calls returned these values before and after the native files and `extensions.com.openai` migration (ran).

| Field | Before | Now |
| --- | --- | --- |
| Marketplace title | None | `pstack` |
| Category | `development`, from the Claude marketplace entry | `Developer Tools` |
| Short description | The full description | "rigorous agent workflows you can parallelize with confidence" |
| Long description | The description in the root manifest | The same text |
| Developer | Lauren Tan, from `author` in the root manifest | The same name |
| Website | Cursor's repository, from `homepage` in the root manifest | This repository |
| Logo | None | `./assets/logo.png` |
| Onboarding skill | None | `pstack:setup-pstack` |
| Policy | `AVAILABLE` and `ON_INSTALL`, by default | The same, stated in the file |
| Skills | 60, with 45 kept out of the model's list | The same |
| Hooks | 0 | 1 (`SessionStart`, `trustStatus: "untrusted"` until approved) |

The terminal UI shows the short description in a list row and cuts off a long one (source). It does not show the logo (source). Nobody has looked at the result in the desktop app.

## Runtime

The adapter is [`docs/harness/codex.md`](../harness/codex.md). Four facts shape it:

- Codex has two sets of subagent tools. Its bundled model catalog assigns one set to each model. Most current models get the set with `followup_task`, and `gpt-5.6-luna` gets the set with `send_input` (ran).
- A subagent shares its parent's folder, sandbox, and approvals (docs).
- Codex spawns a subagent, and overrides a model or an effort, only when the user, `AGENTS.md`, or a skill asks (ran, docs).
- The sandbox keeps `.git/`, `.agents/`, and `.codex/` read-only inside the workspace (source).

## Agent-callable and user-only capabilities

| Capability | Who can start it | Notes | Basis |
| --- | --- | --- | --- |
| Subagent tools (`spawn_agent`, `wait_agent`, plus `send_input`, `resume_agent`, `close_agent` in the `send_input` set or `followup_task`, `send_message`, `interrupt_agent`, `list_agents` in the `followup_task` set) | Agent-callable only when the user, `AGENTS.md`, or an active skill requests subagents (local CLI, App, IDE). | Subagents share parent working directory, sandbox, approval policy, provider, and MCP servers. Parallel writers need separate git worktrees. In the `followup_task` set, `model` or `reasoning_effort` requires `fork_turns: "none"`. Finished threads in the `send_input` set count against concurrency until closed with `close_agent`. | docs, ran |
| `update_plan` | Agent-callable when offered by the session. | Structured plan tracking. | docs |
| Goal tool (start and mark complete on evidence) | Agent-callable for starting and completing on evidence. | Durable thread-scoped completion contract (up to 4,000 characters). | docs |
| `/goal` pause, resume, clear, and budget controls | User-only slash commands. | Lifecycle pause, resume, clear, and budget limits stay user-controlled. | docs |
| `/persistent` (App toggle on `GPT-6.3 Astra`) | User-only UI or slash command. | Supports mid-turn steering and zero-token Resting while waiting on external events. | docs |
| `/plan`, `/review`, `/subagents`, `agents.max_concurrent_threads_per_session` | User-only commands and config. | Read-only planning with fresh-thread handoff, built-in review, thread inspection, and concurrency limit. | docs |

## pstack skill to native feature mapping

| pstack skill or playbook | Codex mapping | Notes | Basis |
| --- | --- | --- | --- |
| `swarm` | Batched `spawn_agent` up to the concurrency limit, `wait_agent`, and `close_agent` in the `send_input` set. | Give each writer its own git worktree and note batching when fan-out exceeds the cap. | docs |
| `arena` | Independent same-vendor `spawn_agent` runs with `fork_turns: "none"` in separate git worktrees. | Skip the cross-vendor judge and state the single-vendor limit. | docs |
| `interrogate` | Parallel read-only `spawn_agent` reviewers (instruct each not to edit files and check `git status` afterward). | Matches OpenAI's guidance favoring read-heavy parallel subagents. | docs |
| `architect`, `blast-radius` | Single thread, escalating to `arena` when broad or contested. | Keep single-thread reasoning until fan-out is earned. | docs |
| `figure-it-out` | Map the Phase A exit predicate to the Codex goal tool (or suggest `/goal`), and batch fan-out with `spawn_agent`. | Keep audit trail files in the workspace. | docs |
| `feature`, `bug-fix`, `perf-issue`, `refactoring`, `hillclimb` | One fresh `spawn_agent` per round (`fork_turns: "none"`). | Steering a running worker (`send_message` or `interrupt_agent`, or `send_input` with `interrupt: true`) is not a resume. Reuse a finished worker (`followup_task` or `send_input`) only in the cases `poteto-mode`'s Subagents section names (checkout, uncommitted changes, or a running process), never sending an author its own verification. | docs |
| `eval` | Batched `spawn_agent` runs across cells in isolated directories. | Single-vendor only. | docs |
| `autonomous-run` | Codex goal tool or `sleep` tool (or timed shell command). | Suggest `/goal` or `/persistent` for long unattended runs. | docs |
| `autopilot-full`, `autopilot-stack` | Batched `spawn_agent` owners in separate worktrees plus independent fresh verification workers. | Suggest `/goal` for root supervision. | docs |
| `multi-phase-plan` | Suggest `/plan` (with fresh-thread handoff) or file-based iterative phase plans. | Keeps planning separate from implementation. | docs |

## Done

- [`docs/harness/codex.md`](../harness/codex.md), with a pointer from the Harness section of poteto-mode.
- `skills/<name>/agents/openai.yaml` for each explicit-only skill, written by `mirror-assets/codex-policy.py`.
- The install, trust, and update lines in `README.md`.
- [`.agents/plugins/marketplace.json`](../../.agents/plugins/marketplace.json), the native marketplace file.
- `extensions.com.openai` in root [`plugin.json`](../../plugin.json), carrying `interface`, `onboardingSkill`, and `"hooks": "./hooks/codex-hooks.json"` (replacing the removed `.codex-plugin/plugin.json`).
- [`hooks/codex-hooks.json`](../../hooks/codex-hooks.json) and shared [`scripts/session-start.mjs`](../../scripts/session-start.mjs) for automatic poteto-mode activation on `SessionStart`.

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

### The OpenAI extension and SessionStart hook

Empirical testing on Codex CLI 0.175.0 settled where Codex metadata and hooks must live (ran):

- When a portable root `plugin.json` exists, Codex 0.175.0 does not auto-discover `hooks/hooks.json` and ignores hooks declared inside `.codex-plugin/plugin.json` (ran). Plugin hooks load only from `extensions.com.openai.hooks` in root `plugin.json` (ran).
- Once `extensions.com.openai` exists in root `plugin.json`, Codex ignores `.codex-plugin/plugin.json` completely instead of merging the two (ran). Putting only `hooks` in root `plugin.json` caused `logo`, `shortDescription`, and `onboardingSkill` to revert (ran).
- Moving the full `interface` block, `onboardingSkill`, and `"hooks": "./hooks/codex-hooks.json"` into `extensions.com.openai` in root `plugin.json` and removing `.codex-plugin/plugin.json` preserves every `plugin/read` field while loading the hook cleanly (ran).
- With `extensions.com.openai` in root `plugin.json`, `agy plugin validate .` exits 0 with zero errors (only the expected `.antigravity-plugin/plugin.json` shadow warning), `claude plugin validate --strict .` exits 0, and `grok plugin validate .` exits 0 (ran). `mirror-assets/packaging-check.py` exempts `extensions` when comparing root `plugin.json` with `.claude-plugin/plugin.json`, validates `extensions.com.openai`, and asserts that `.codex-plugin/plugin.json` does not exist.

Because `extensions.com.openai.interface` replaces the whole `interface` block that Codex builds from root `plugin.json` (source), it restates what the root manifest already says:

| Field | Value | Why |
| --- | --- | --- |
| `displayName` | `pstack` | The plugin name. |
| `shortDescription` | The last sentence of `description` in the root manifest. | A list row shows this field. |
| `longDescription` | `description` in the root manifest, word for word. | Codex would otherwise drop it from the `interface` block. |
| `developerName` | `author.name` in the root manifest. | The same. |
| `category` | `Developer Tools` | The value in the marketplace entry. |
| `websiteURL` | This repository. | Its README has the Codex install lines and links the adapter. Before, Codex took Cursor's repository from `homepage`. |
| `logo` | `./assets/logo.png` | The logo that Cursor's manifest already names. |

When a sync changes `description` or `author` in the root manifest, preserve `extensions.com.openai` and update the copied fields. [`MIRROR.md`](../../MIRROR.md) has the step.

[`hooks/codex-hooks.json`](../../hooks/codex-hooks.json) wraps `SessionStart` in `{"hooks": {"SessionStart": [...]}}` with matcher `"startup|clear|compact"` and a quoted string `command` (`node "${PLUGIN_ROOT}/scripts/session-start.mjs" --harness codex`). Codex requires a string `command` rather than Claude Code's `args` array, which is why Codex has its own hook file (ran). It omits `statusMessage` so the UI does not print a misleading loading banner when opt-out causes the hook to emit `{}`.

Behavior verified against a local loopback `/responses` capture stub on Codex CLI 0.175.0 (ran):

- `scripts/session-start.mjs` emits `{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"..."}}` under 1,000 characters even on 133-character spaced paths (703 characters at the repo root and 885 characters on a 133-character spaced path, printing `Plugin root: <pluginRoot>` once, well below Codex's ~2,500-token spill threshold). Codex injects that text verbatim as a `role: "developer"` message. The payload gates reading `skills/poteto-mode/SKILL.md` and `docs/harness/codex.md` on the first tool call, skips a file only if its full text is already in context, opens with a skip guard for spawned workers, and tells a non-worker to stay single-agent on casual prompts and follow the adapter before spawning agents, workflows, or swarms.
- Missing or unknown `--harness` flags, empty or TTY stdin, malformed JSON, and non-object JSON all fail open to `{}` with exit `0` (ran).
- Subagents spawned via `spawn_agent` fire `SubagentStart` only and do not fire `SessionStart` or receive the parent's `SessionStart` `additionalContext`.
- `resume` and `fork` would append duplicate `developer` messages on top of the persisted `startup` message, so matcher `"startup|clear|compact"` (plus a script guard) skips them.
- `hooks` is enabled by default (`codex features list` reports `hooks = stable, true`). After `codex plugin add`, the hook starts `untrusted` and `codex exec` skips it with zero errors while all 60 skills stay loaded. Trusting once via `/hooks` (CLI) or **Settings > Hooks** (Desktop) enables execution. Editing `scripts/session-start.mjs` invalidates the 2-part trust hash (docs, ran).
- Set `PSTACK_DISABLE_SESSION_HOOK=1` (or `true`, case-insensitive, while `0` and `false` keep the hook active) or create `~/.agents/pstack-session-hook-off` to opt out without revoking trust. The sentinel file supports GUI apps launched from the macOS Dock or Spotlight that do not inherit shell environment variables.
- `hooks/codex-hooks.json` invokes bare `node`. On macOS, Codex Desktop launched from the Dock inherits launchd's minimal `PATH`, so users whose `node` comes only from `nvm` or another shell-managed version manager need `node` on launchd's `PATH` or symlinked at `/usr/local/bin/node` or `/opt/homebrew/bin/node`. Otherwise the hook exits 127 and fails open silently (untested in Desktop).
- A plugin with hooks is ineligible for the public OpenAI Plugins Directory (docs), which is already out of scope for this mirror.

### The onboarding skill

OpenAI's guide lets a plugin name one skill that runs when the user starts setup after install (docs). Root `plugin.json` sets `extensions["com.openai"].onboardingSkill` to `"./skills/setup-pstack/SKILL.md"`.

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
| [A pointer line in every skill](#a-pointer-line-in-every-skill) | The adapter in every skill without hooks, by a generated copy of the skills. | Untested. |
| [Skill presentation](#skill-presentation) | A display name and a default prompt for each skill. | Ran on one skill. |
| [An `AGENTS.md` block](#an-agentsmd-block) | A second road to the adapter. | Untested. |
| [Subagent settings](#subagent-settings) | Larger fan-outs, and a default effort. | docs |
| [Effort for default roles](#effort-for-default-roles) | A cheaper default. | A judgment call. |
| [Wider distribution](#wider-distribution) | The public directory, a workspace, other marketplaces. | Not ours, or unknown. |

### Default prompts

`interface.defaultPrompt` holds up to three starter prompts, each capped at 128 characters (docs). All 64 manifests in OpenAI's curated repository set it (docs).

- **Adds.** One click from the plugin's page to a first task.
- **Costs.** 45 of the 60 skills (including `poteto-mode` and all 24 `principle-*` skills) are explicit-only, while 15 workflow, review, and writing skills are model-invocable. Onboarding already covers `pstack:setup-pstack`, and starting `/poteto-mode` manually still requires a mention such as `$pstack:poteto-mode`. The terminal UI turns a typed `$name` into a mention itself (source). Nobody could check whether the desktop app does the same for a starter prompt.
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

### A pointer line in every skill

Cursor solves the same problem for Claude Code with a generated copy of pstack. Its script adds a line to each skill that uses Cursor names: read the adapter once per session. See [Cursor](./cursor.md).

- **Adds.** Every skill points to its adapter even when a user has not trusted hooks, in every harness that gets a generated copy. A generated copy also moves the plugin out of the marketplace root, and Grok Build's marketplace accepted a plugin there (ran). See [Packaging](./packaging.md#one-marketplace-file-for-each-harness).
- **Costs.** A generator, a check that fails when the copy is stale, and a second tree of skills in the repository for each harness.
- **Tested.** No.

### Skill presentation

A skill's `agents/openai.yaml` can also hold an `interface` block with `display_name`, `short_description`, `icon_small`, `icon_large`, `brand_color`, and `default_prompt` (source). Its `policy` can also limit a skill to a product with `products` (source).

- **Adds.** A display name and a default prompt for each skill in Codex's skill list.
- **Costs.** `mirror-assets/codex-policy.py` writes those files and marks them "Do not edit". The script must write the new block too, and it needs a source for 60 display names.
- **Tested.** On one skill. Codex returned the interface, and the skill stayed explicit-only (ran).

### An `AGENTS.md` block

A user can add a few lines to `~/.codex/AGENTS.md`: read the Codex adapter before a pstack skill, and pstack skills may spawn subagents.

- **Adds.** A road to the adapter that does not pass through poteto-mode or hooks. An explicit grant for the subagents that Codex otherwise refuses to spawn.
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

- **The public Plugins Directory.** OpenAI lists public plugins once for ChatGPT and Codex, after a review (docs). That step belongs to pstack's author, not to a mirror. Plugins with hooks are also ineligible for the public directory (docs).
- **A workspace.** An admin can publish a local plugin to a workspace, or import a marketplace from GitHub (docs). Nobody checked whether that import accepts the Claude-format marketplace file.
- **Another marketplace.** Any marketplace can list pstack with the source `{"source": "url", "url": "https://github.com/netbrah/pstack.git"}`. Codex installed pstack from such an entry (ran).
- **Nothing to do.** MCP servers, apps, plugin templates, and the MCP UI extensions all need an MCP server. pstack has none.

## Open questions

- Does a live turn on the older `send_input` tool set follow `docs/harness/codex.md` (untested; live runs exercised the `followup_task` v2 set)?
- Does the ChatGPT desktop app show a marketplace that the CLI added? OpenAI's guide implies it.
- Does the desktop app show the title, the category, and the logo as `plugin/read` returns them?
- Does the setup step after install run `setup-pstack`, and does that read well as a first step?
- Do pstack skills work in ChatGPT Work, where the tools can differ from Codex?
- Which marketplace files does the workspace import accept?

## Sources

| Source | Used for | Opened |
| --- | --- | --- |
| [openai/codex](https://github.com/openai/codex) | Tool schemas, manifest and marketplace discovery, skill metadata, sandbox paths. | Yes, at `17d448d`, `68a2a73`, and `90404df`. |
| [openai/plugins](https://github.com/openai/plugins) | OpenAI's curated marketplace and its plugins. Its `plugin-creator` skill holds a specification of both files, in `.agents/skills/plugin-creator/references/plugin-json-spec.md`. | Yes, at `31d70cc`. |
| `codex-cli` 0.175.0 and 0.177.1 | Marketplace install/upgrade, `app-server` `plugin/read` and `hooks/list`, local `/responses` `SessionStart` capture, subagent and `resume`/`fork` probes. | Yes, ran on 2026-12-12 and 2026-12-22. |
| [Hooks](https://learn.chatgpt.com/docs/hooks) | `SessionStart` schema, trust review, `compact` behavior, script edit trust invalidation. | A local snapshot, read on 2026-12-22. |
| [Package your plugin](https://developers.openai.com/plugins/build/plugins) | Manifests, marketplaces, the OpenAI extension, onboarding, hooks. | Local snapshot, read on 2026-12-11 and 2026-12-22. |
| [Plugins](https://learn.chatgpt.com/docs/plugins) | Which surface loads plugins. | A local snapshot. |
| [Build plugins](https://learn.chatgpt.com/docs/build-plugins) | The `@` mention in ChatGPT. | A local snapshot. |
| [Plugin Extensions](https://developers.openai.com/plugins/build/extensions) | The MCP UI extensions, which pstack does not use. | A local snapshot. |
| [Submit plugins](https://developers.openai.com/plugins/deploy/submission) | Public directory eligibility and hook restrictions. | A local snapshot, read on 2026-12-22. |
| Subagents, long-running work, and goals (`subagents.md`, `long-running-work.md`, `using_goals_in_codex.md`, `responses-multi-agent.md`) | Custom agents, `[agents]` settings, when Codex delegates, interactive worker tools, `/goal`, `/persistent`, `/plan`. | Local snapshots, read on 2026-12-22. |
| [Import and sync plugins from GitHub](https://learn.chatgpt.com/docs/enterprise/plugin-management) | The workspace import. | No. "Build plugins" names it. |
