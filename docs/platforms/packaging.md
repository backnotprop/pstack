# Packaging

What pstack ships for installs, which harness reads each file, and how the pieces stay consistent. Read [the blueprint](./README.md) first for the words.

Checked on 2026-12-23 with Antigravity CLI (`agy`) 1.6.2, Claude Code 2.1.355, Codex CLI 0.175.0 (building on earlier 2026-12-12 checks on Codex CLI 0.177.1 and `skills` CLI 1.10.1), and Grok Build 2.0.21 (`public 1.0.112`). The validation, install, and hook-load checks used throwaway home directories.

## Shared formats

| Format | What it defines | How pstack uses it | Source |
| --- | --- | --- | --- |
| Agent Skills | The `SKILL.md` format and the layout of a skill folder. | Every skill. | [agentskills/agentskills](https://github.com/agentskills/agentskills) |
| Agent Plugins 1.0.0 | A portable plugin: a root `plugin.json`, skills in `skills/`, MCP servers in `mcp.json`. | The root `plugin.json`. | [agentplugins/agent-plugins-spec](https://github.com/agentplugins/agent-plugins-spec) |
| `skills` CLI | A tool that copies skill folders into the harness that you pick. | The standalone install. | [vercel-labs/skills](https://github.com/vercel-labs/skills) |
| AGENTS.md | A file of always-on instructions for coding agents. | pstack ships none. The adapters map Cursor's rules to it. | [agentsmd/agents.md](https://github.com/agentsmd/agents.md) |
| MCP | Tool servers. | pstack ships none. | [modelcontextprotocol/modelcontextprotocol](https://github.com/modelcontextprotocol/modelcontextprotocol) |

The Agent Plugins specification settles some things and leaves the rest to each harness (docs, at commit `a22c493`):

- The root `plugin.json` is the one portable manifest. It needs `$schema` and `name`. It can carry `version`, `description`, `author`, `homepage`, `repository`, `license`, and `keywords`.
- Version 1.0.0 standardizes two component types, skills and MCP servers. Commands, hooks, subagent definitions, rules, and LSP servers are outside it, because they differ too much between harnesses.
- A 1.1.0 draft adds portable root `hooks.json` (`hooks.SessionStart`), which requires bumping root `plugin.json` `$schema` to 1.1.0. pstack stays on 1.0.0 because Antigravity CLI `<1.6.1` and App `<2.39.0` reject 1.1.0 plugins, and Cursor, Claude Code, Codex, and Grok Build do not load 1.1.0 portable hooks (docs, ran).
- Provider-only data goes under `extensions`, keyed by a reverse-domain namespace such as `com.openai`, or in a top-level folder with that name. A harness ignores a namespace that it does not implement.
- The specification says nothing about marketplaces. Each harness has its own catalog file.
- Its steering committee lists people from Amazon, Cursor, Google DeepMind, Microsoft, OpenAI, and Vercel. Anthropic and xAI are not on that list.

So two parts of pstack are portable, the root `plugin.json` and `skills/`. Everything else in this page is per harness.

## Files in this repository

"Upstream" means that Cursor owns the file and a sync brings its changes. "Mirror" means that this repository owns it. See [`MIRROR.md`](../../MIRROR.md).

| File | Owner | Read by | Purpose |
| --- | --- | --- | --- |
| `plugin.json` | Upstream, with mirror extension | Codex (ran). Grok Build (ran). Ignored by Antigravity because `.antigravity-plugin/plugin.json` wins (ran). Ignored by Claude Code (ran). | The portable manifest: name, version, description, plus `extensions.com.openai` carrying Codex `interface`, `onboardingSkill`, and `"hooks": "./hooks/codex-hooks.json"`. |
| `.cursor-plugin/plugin.json` | Upstream | Cursor (docs). A last fallback for Codex (source) and Grok Build (ran). | Cursor's manifest. It also names `skills/`, `agents/`, the logo, and a category. |
| `.antigravity-plugin/plugin.json` | Mirror | Antigravity (ran). Ignored by Claude Code, Codex, and Grok Build (ran). | Antigravity's native v1 manifest (`displayName`, `logo: "assets/logo.png"`, matching metadata). Takes precedence over root `plugin.json` (`agentPluginsSpec: false`, clears `no logo` note). |
| `.claude-plugin/plugin.json` | Mirror | Claude Code (ran). A fallback for Codex (source) and Grok Build (ran). | Claude's manifest. A copy of the root manifest (minus `extensions`), with a mirror revision (`0.15.51+mirror.3`) and `"hooks": "./hooks/claude-hooks.json"`. |
| `.claude-plugin/marketplace.json` | Mirror | Claude Code (ran). A fallback for Codex (source) and Grok Build (docs). | Claude's marketplace `pstack`, with one plugin `pstack` at `./`. |
| `.agents/plugins/marketplace.json` | Mirror | Codex (ran). Ignored cleanly by Antigravity (ran). | Codex's marketplace `pstack`: a title, a policy, a category, and the same plugin at `./`. |
| `.grok-plugin/marketplace.json` | Mirror | Grok Build (ran). | Grok Build's marketplace `pstack`, with the same plugin by URL. |
| `hooks.json` | Mirror | Antigravity (ran). Ignored by Claude Code, Codex, Grok Build, and Cursor (ran, docs). | Antigravity native flat `SessionStart` hook (`poteto-mode`) running `node ./scripts/session-start.mjs --harness antigravity`. |
| `hooks/claude-hooks.json` | Mirror | Claude Code via `.claude-plugin/plugin.json` (ran). Ignored by other harnesses (ran). | Claude Code wrapped `SessionStart` hook (`startup|clear|compact`, exec `args` form). |
| `hooks/codex-hooks.json` | Mirror | Codex via `extensions.com.openai.hooks` in root `plugin.json` (ran). Ignored by other harnesses (ran). | Codex wrapped `SessionStart` hook (`startup|clear|compact`, quoted string `command`, no `statusMessage`). |
| `scripts/session-start.mjs` | Mirror | Antigravity, Claude Code, and Codex `SessionStart` hooks (ran). | Zero-dependency Node.js ESM script (mode `0755`) resolving `<pluginRoot>` from `import.meta.url`, requiring explicit `--harness`, failing open to `{}` on empty, TTY, malformed, or non-object stdin, emitting each harness's work-gated under-1,000-character poteto-mode activation payload (703 to 793 characters at the repo root, and 885 to 975 characters on 133-character spaced paths), skipping subagents, Claude `agent_type` delegates (`pstack:poteto-agent`, `pstack:comment-sicko`), and `resume` or `fork`, and honoring both `PSTACK_DISABLE_SESSION_HOOK` (`1` or `true`) and `~/.agents/pstack-session-hook-off`. Kept in `scripts/` instead of `bin/` because Cowork and claude.ai reject top-level `bin/` (docs). |
| `skills/<name>/SKILL.md` | Upstream, with mirror edits | Every harness. | The skills, including mirror updates in `skills/poteto-mode/SKILL.md`, `skills/setup-pstack/SKILL.md`, `skills/swarm/SKILL.md`, `skills/arena/SKILL.md`, `skills/interrogate/SKILL.md`, and progressive disclosure marks managed by `mirror-assets/skill-disclosure.py` (15 model-invocable, 45 explicit-only). |
| `skills/<name>/agents/openai.yaml` | Mirror, generated | Codex (ran). | Marks the 45 explicit-only skills for Codex. `mirror-assets/codex-policy.py` writes it from `disable-model-invocation: true`. |
| `mirror-assets/skill-disclosure.py` | Mirror | Maintainers and CI (ran). | Declarative 15-skill model-invocable allowlist enforced by `mirror-assets/packaging-check.py`. Run before `mirror-assets/codex-policy.py` after every upstream sync. |
| `agents/poteto-agent.md`, `agents/comment-sicko.md` | Upstream, with mirror fix | Cursor (docs). Claude Code (ran). Grok Build (ran). Antigravity loads both agents (`agents: 2`) now that this mirror drops the `model:` line from `agents/poteto-agent.md` (matching `backnotprop/pstack` commit `43ce07f` and preserving `CLAUDE_CODE_SUBAGENT_MODEL` in Claude Code) (ran, docs). Codex ignores both (ran). | Subagent definitions, neither carrying a `model:` key. |
| `skills/no-comments/references/comment-sicko.md` | Mirror, a copy | Any harness that does not register the subagent. | The same prompt, where a standalone install can reach it. |
| `docs/harness/claude-code.md` | Upstream | Agents in Claude Code. | Cursor's adapter. |
| `docs/harness/claude-cowork.md`, `codex.md`, `antigravity.md`, `grok-build.md` | Mirror | Agents in that harness. | This mirror's adapters. |
| `automations/` | Upstream | Cursor only. | Cursor Automations. |
| `assets/logo.png` | Upstream | Cursor's manifest (docs). Antigravity's `.antigravity-plugin/plugin.json` (ran). Codex's `extensions.com.openai.interface` in root `plugin.json` (ran). | The plugin logo. |
| `docs/platforms/` | Mirror | Maintainers. | These pages. |
| `mirror-assets/packaging-check.py` | Mirror | Maintainers. | Validates all manifests (including `.antigravity-plugin/plugin.json` and `extensions.com.openai.interface`), hook manifest shapes, executable bit `0755` on `scripts/session-start.mjs`, forbidden paths (`hooks/hooks.json`, `bin/`, `rules/`, `.codex-plugin/plugin.json`), absent `model:` frontmatter key on both `agents/*.md`, and untracked-file-aware Claude mirror revision checks. |
| `mirror-assets/test-session-start.mjs` | Mirror | Maintainers. | Unit tests (`node --test`) verifying `scripts/session-start.mjs` across Antigravity, Claude Code, and Codex, including 130-character spaced paths, strict fail-open stdin, env and sentinel opt-outs, and delegate, `resume`, and `fork` guards. |

## Which manifest each harness reads

| Harness | Manifest, in the order it looks | Basis |
| --- | --- | --- |
| Cursor | `.cursor-plugin/plugin.json`. | docs |
| Claude Code | `.claude-plugin/plugin.json`. It took the version and `"hooks"` from this file and not from the root manifest. | ran |
| Codex | Root `plugin.json` when it declares an Agent Plugins schema, taking Codex metadata, `onboardingSkill`, and `hooks` from `extensions.com.openai`. Once `extensions.com.openai` exists in root `plugin.json`, Codex ignores `.codex-plugin/plugin.json` completely, so `.codex-plugin/plugin.json` was removed. Without a root manifest, Codex falls back to `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, then `.cursor-plugin/plugin.json`. | ran, source |
| Antigravity | `.antigravity-plugin/plugin.json`, then `.gemini-plugin/plugin.json`, then root `plugin.json`. A pure `.claude-plugin/plugin.json` does not load directly without `agy plugin install` conversion. | ran |
| Grok Build | The root `plugin.json`, then `.grok-plugin/plugin.json`, `.claude-plugin/plugin.json`, then `.cursor-plugin/plugin.json`. A manifest is optional. | ran, docs |

## Which marketplace file each harness reads

| Harness | Marketplace file, in the order it looks | Basis |
| --- | --- | --- |
| Cursor | `.cursor-plugin/marketplace.json` in `cursor/plugins`. This mirror ships none. | docs |
| Claude Code | `.claude-plugin/marketplace.json`. | ran |
| Codex | `.agents/plugins/marketplace.json`, `.agents/plugins/api_marketplace.json`, `.claude-plugin/marketplace.json`, then `.cursor-plugin/marketplace.json`. It uses the first one that exists. OpenAI's guide calls the Claude file "legacy-compatible". | source, docs |
| Grok Build | `.grok-plugin/marketplace.json`, then the `.claude-plugin/` equivalent. | docs, ran |
| Antigravity | None for third-party git repositories. It installs a plugin from a URL, and `.agents/plugins/marketplace.json` causes zero collision in Antigravity workspaces. | ran, docs |

pstack ships the first file in each of the three marketplace lists.

## SessionStart hooks and why `hooks/hooks.json` is omitted

pstack ships no `hooks/hooks.json` and no top-level `bin/` directory. `hooks/hooks.json` collides across four harnesses:

- Cursor auto-discovers `hooks/hooks.json` when `.cursor-plugin/plugin.json` omits `"hooks"` and expects flat camelCase `sessionStart` (docs).
- Grok Build auto-discovers `hooks/hooks.json` and expects Claude Code's nested `SessionStart` format while rejecting flat arrays at runtime (ran).
- Claude Code auto-discovers `hooks/hooks.json` and merges it with `.claude-plugin/plugin.json` `"hooks"` (ran).
- Antigravity ignores `hooks/hooks.json` and warns under `agy plugin validate --strict` (ran).

Top-level `bin/` is forbidden because claude.ai and Cowork reject plugins that contain a top-level `bin/` directory (docs). Instead, each supported harness points to its own hook manifest and shares [`scripts/session-start.mjs`](../../scripts/session-start.mjs), while `/poteto-mode` remains the single manual slash skill. Users can opt out everywhere by setting `PSTACK_DISABLE_SESSION_HOOK=1` (or `true`, case-insensitive, while `0` and `false` keep the hook active) or by creating `~/.agents/pstack-session-hook-off` (which also works in GUI apps launched from the macOS Dock or Spotlight).

All three hook manifests invoke bare `node`. On macOS, GUI apps launched from the Dock or Spotlight inherit launchd's minimal `PATH`, so users whose `node` comes only from `nvm` or another shell-managed version manager need `node` on launchd's `PATH` or symlinked at `/usr/local/bin/node` or `/opt/homebrew/bin/node`. Otherwise the hook exits 127 and fails open silently.

| Harness | Hook manifest | Declared from | Format and stdout | Notes | Basis |
| --- | --- | --- | --- | --- | --- |
| Antigravity | `hooks.json` | Auto-loaded at plugin root | Flat `SessionStart` array, relative `node ./scripts/session-start.mjs --harness antigravity`. Strict camelCase `{"injectSteps":[{"systemMessage":{"systemMessage":"..."}}]}` under 1,000 chars even on 133-char spaced paths (891 chars). | Skips subagents when `rootConversationId !== conversationId`, plus prompt guard for workflow agents and swarm workers. Interactive `/plugin` (CLI 1.6.2) and App (2.42.0) prompt for hook review. Skipped under `--remote-agent`. | ran, docs |
| Claude Code | `hooks/claude-hooks.json` | `.claude-plugin/plugin.json` `"hooks"` | Wrapped `hooks.SessionStart`, matcher `startup|clear|compact`, exec `args` form. `hookSpecificOutput.additionalContext` under 1,000 chars even on 133-char spaced paths (975 chars, well under the 10,000-char spill cap). | Subagents fire `SubagentStart`. Script also skips `agent_type` in `["pstack:poteto-agent", "pstack:comment-sicko"]` and guards split-pane teammates. Cowork runs hooks. claude.ai Chat ignores hooks. | ran, docs |
| Codex | `hooks/codex-hooks.json` | Root `plugin.json` `extensions.com.openai.hooks` | Wrapped `hooks.SessionStart`, matcher `startup|clear|compact`, quoted string `command` (no `statusMessage`). `hookSpecificOutput.additionalContext` under 1,000 chars even on 133-char spaced paths (885 chars), injected as `role: "developer"`. | Starts `untrusted` after `codex plugin add` (all 60 skills still work). Trust once via `/hooks` or **Settings > Hooks**. Subagents fire `SubagentStart`. | ran, docs |
| Grok Build | None | None | Not shipped | `SessionStart` fires asynchronously and ignores stdout. `UserPromptSubmit` cannot inject context. | ran, docs |
| Cursor | None | None | Not shipped | Upstream-owned and untested here. Omitting `hooks/hooks.json` leaves Cursor collision-free. | docs |

## One marketplace file for each harness

Each of the three files names the marketplace `pstack` and lists one plugin, `pstack`. The files differ in how the entry points to the plugin.

| Harness | File | Source in the entry | Why |
| --- | --- | --- | --- |
| Claude Code | `.claude-plugin/marketplace.json` | `"./"` | The plugin is the repository that holds the file. A branch or a fork installs its own copy. |
| Codex | `.agents/plugins/marketplace.json` | `{"source": "local", "path": "./"}` | The same. The native file also carries a title, a policy, and a category. |
| Grok Build | `.grok-plugin/marketplace.json` | `{"source": "url", "url": "https://github.com/netbrah/pstack.git"}` | Grok Build rejects a plugin that sits at the marketplace root. |

What each harness did with each source form:

| Source in the entry | Claude Code | Codex | Grok Build |
| --- | --- | --- | --- |
| The marketplace root, `./` | Installs (ran). | Installs (ran). | Rejected with "marketplace path is empty" (ran). |
| A URL, `https://github.com/netbrah/pstack.git` | Installs (ran). | Installs (ran). | Installs (ran). |
| A subfolder that holds a copy of the plugin, such as `"./plugins/pstack"` | Not run. | Not run. | Installs (ran). |

Grok Build rejected every spelling of the root that was tried: `./`, `.`, `./.`, and the object form `{"type": "local", "path": "./"}` (ran). It also rejected a repository that has manifests and no marketplace file (ran).

The URL source has four costs, so only the Grok Build file uses it:

- The entry names one repository. A fork that keeps the file installs from `netbrah/pstack` until it edits the URL.
- The plugin comes from the default branch on GitHub. That holds also when someone adds the marketplace from another branch or from a local checkout (ran).
- Each install clones the repository a second time.
- The entry pins no commit. A Grok Build deployment that requires pinned commits refuses such an entry (docs).

One file could serve both Claude Code and Grok Build, because a URL source in `.claude-plugin/marketplace.json` installed in all three harnesses (ran). That option is not taken. Claude Code would then install the default branch of `netbrah/pstack` also when the marketplace comes from a branch, a fork, or a local checkout.

The providers' own marketplaces use both forms (docs). OpenAI's lists 62 of its 65 plugins from a subfolder, and Cursor's lists every plugin that way. Anthropic's lists 161 of its 316 plugins by URL. xAI's lists 33 of its 37 by URL, each pinned to a commit with `sha`.

For pstack, the subfolder form means a generated copy of the plugin, as Cursor makes for Claude Code. See [Cursor](./cursor.md#how-cursor-ships-pstack-to-claude-code).

## Identity

Keep these three values fixed. Every install command and every user's configuration holds them.

| Value | Where it is set | Who depends on it |
| --- | --- | --- |
| Plugin name `pstack` | `name` in each manifest and in the marketplace entry. | Every harness. Anthropic calls the name an immutable slug, because a rename breaks installs (docs). OpenAI uses it as the plugin identifier and the skill namespace (docs). |
| Marketplace name `pstack` | `name` in each of the three marketplace files. | The plugin id `pstack@pstack` in Claude Code and Codex. A Codex install kept that id when it moved from the Claude file to the native file (ran). |
| Version | `version` in the root `plugin.json`, which Cursor bumps. | Codex and Grok Build read it there (ran). Antigravity reads `.antigravity-plugin/plugin.json`, which mirrors the root version (ran). Claude Code reads `.claude-plugin/plugin.json` (ran), which holds the same version plus a mirror revision, currently `0.15.51+mirror.3`. |

The skill prefix follows from the plugin name: `/pstack:<name>` in Claude Code, `$pstack:<name>` in Codex, and `/<name>` (or `/pstack:<name>` when ambiguous) in Grok Build (docs). Antigravity documentation lists both `/pstack:<name>` and `/<name>` (docs).

## Where an install lands

Antigravity, Claude Code, Codex, and Grok Build each copy the whole repository, so `docs/harness/` and `scripts/` are on disk beside the skills (ran). Both `scripts/session-start.mjs` and the Harness section of poteto-mode rely on that layout.

| Harness | Folder | Basis |
| --- | --- | --- |
| Antigravity | `~/.gemini/config/plugins/pstack/`, or `.agents/plugins/` in one workspace. | ran |
| Claude Code | `~/.claude/plugins/cache/pstack/pstack/<version>/` | ran |
| Codex | `~/.codex/plugins/cache/pstack/pstack/<version>/` | ran |
| Grok Build | `~/.grok/installed-plugins/pstack-<hash>/` | ran |

## How an install picks up a change

| Harness | Update | Basis |
| --- | --- | --- |
| Antigravity | Re-run `agy plugin install https://github.com/netbrah/pstack`. There is no `agy plugin update` command, and reinstalling overwrites in place even at the same `version`. | ran |
| Claude Code | `claude plugin marketplace update pstack`, then `claude plugin update pstack@pstack`. The update installs new files only when `version` in `.claude-plugin/plugin.json` differs from the installed version. A new commit with the same version changed nothing in the installed copy. | ran |
| Codex | `codex plugin marketplace upgrade pstack`. It refreshed the installed files between two commits with the same `version`. The same command moved an install to the native marketplace file. | ran |
| Grok Build | `grok plugin update pstack`. Plugins also update at session start unless a policy turns that off. | docs |

Cursor sets the version. So a change that only this mirror makes, such as a new adapter or hook, reaches Antigravity and Codex installs without a version bump. Without help, the same change would wait for Cursor's next version before it reached a Claude Code install. The mirror revision closes that gap. `.claude-plugin/plugin.json` holds the root version plus `+mirror.<n>`, currently `0.15.51+mirror.3`. [`MIRROR.md`](../../MIRROR.md) says when to raise `n`, and `mirror-assets/packaging-check.py` fails when a change did not. A Claude Code install at `0.15.51` updated to `0.15.51+mirror.1` (ran).

Claude Code updates when the two strings differ. It updated to a lower version too (ran). It names the cache folder `0.15.51-mirror.1` (ran).

Two more facts about Claude Code. Auto-update is off for a third-party marketplace unless the user turns it on (repo). A marketplace that a user adds from a local folder is read in place, so an edit there applies at the next session with no update (ran).

## Install a branch

Use these to check a pull request before it merges. Each one installed the branch, not the default branch (ran).

| Harness | Command |
| --- | --- |
| Antigravity | `agy plugin install https://github.com/netbrah/pstack/tree/<branch>` |
| Claude Code | `claude plugin marketplace add netbrah/pstack#<branch>`, then `claude plugin install pstack@pstack` |
| Codex | `codex plugin marketplace add netbrah/pstack --ref <branch>`, then `codex plugin add pstack@pstack` |
| Grok Build | `grok plugin install netbrah/pstack@<branch> --trust` |

Grok Build's marketplace takes `--git-ref <branch>` too. That flag picks the marketplace file only, and the plugin still comes from the default branch (ran).

## Standalone skills

The `skills` CLI copies skill folders and nothing else. A standalone install has no `docs/` folder, no `agents/` folder, and no `SessionStart` hook.

| Harness | `--agent` | Project folder | User folder | Basis |
| --- | --- | --- | --- | --- |
| Claude Code | `claude-code` | `.claude/skills/` | `~/.claude/skills/` | docs |
| Codex | `codex` | `.agents/skills/` | `~/.agents/skills/` | ran |
| Cursor | `cursor` | `.agents/skills/` | `~/.cursor/skills/` | docs |
| Antigravity | `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` (also reads `~/.agents/skills/` at lower priority) | docs |
| Grok Build | `grok` | `.grok/skills/` | `~/.grok/skills/` | ran for the project folder |
| OpenCode | `opencode` | `.agents/skills/` | `~/.config/opencode/skills/` | docs |
| Pi | `pi` | `.agents/skills/` | `~/.agents/skills/` | docs |

The `docs` rows come from [`docs/agents.md` in vercel-labs/skills](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) at commit `d6a9216`. One row disagrees with this repository: the Harness section of poteto-mode names `.pi/skills/` and `~/.pi/agent/skills/` for Pi. Nobody has checked which folders Pi reads.
