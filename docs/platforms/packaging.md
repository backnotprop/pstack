# Packaging

What pstack ships for installs, which harness reads each file, and how the pieces stay consistent. Read [the blueprint](./README.md) first for the words.

Checked on 2026-12-12 with Claude Code 2.1.341, Codex CLI 0.177.1, Grok Build 1.0.106, and `skills` CLI 1.10.1. The install and load checks used throwaway home directories.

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
- Version 1.0.0 standardizes two component types, skills and MCP servers. Commands, hooks, subagent definitions, rules, and LSP servers are outside it, because they differ too much between harnesses. A 1.1.0 draft adds hooks.
- Provider-only data goes under `extensions`, keyed by a reverse-domain namespace such as `com.openai`, or in a top-level folder with that name. A harness ignores a namespace that it does not implement.
- The specification says nothing about marketplaces. Each harness has its own catalog file.
- Its steering committee lists people from Amazon, Cursor, Google DeepMind, Microsoft, OpenAI, and Vercel. Anthropic and xAI are not on that list.

So two parts of pstack are portable, the root `plugin.json` and `skills/`. Everything else in this page is per harness.

## Files in this repository

"Upstream" means that Cursor owns the file and a sync brings its changes. "Mirror" means that this repository owns it. See [`MIRROR.md`](../../MIRROR.md).

| File | Owner | Read by | Purpose |
| --- | --- | --- | --- |
| `plugin.json` | Upstream | Codex (ran). Grok Build (ran). Antigravity (repo). | The portable manifest: name, version, description. |
| `.cursor-plugin/plugin.json` | Upstream | Cursor (docs). A last fallback for Codex (source) and Grok Build (ran). | Cursor's manifest. It also names `skills/`, `agents/`, the logo, and a category. |
| `.claude-plugin/plugin.json` | Mirror | Claude Code (ran). A fallback for Codex (source) and Grok Build (ran). | Claude's manifest. A copy of the root manifest, with a mirror revision on the version. |
| `.claude-plugin/marketplace.json` | Mirror | Claude Code (ran). A fallback for Codex (source) and Grok Build (docs). | Claude's marketplace `pstack`, with one plugin `pstack` at `./`. |
| `.agents/plugins/marketplace.json` | Mirror | Codex (ran). | Codex's marketplace `pstack`: a title, a policy, a category, and the same plugin at `./`. |
| `.codex-plugin/plugin.json` | Mirror | Codex (ran). | Codex-only metadata on top of the root manifest: the descriptions, a category, a website, the logo, and the onboarding skill. |
| `.grok-plugin/marketplace.json` | Mirror | Grok Build (ran). | Grok Build's marketplace `pstack`, with the same plugin by URL. |
| `skills/<name>/SKILL.md` | Upstream, with mirror edits | Every harness. | The skills. |
| `skills/<name>/agents/openai.yaml` | Mirror, generated | Codex (ran). | Marks a skill explicit-only for Codex. `mirror-assets/codex-policy.py` writes it. |
| `agents/poteto-agent.md`, `agents/comment-sicko.md` | Upstream, with one mirror fix | Cursor (docs). Claude Code (ran). Grok Build (ran). Antigravity loads `comment-sicko` only (repo). Codex ignores both (ran). | Subagent definitions. |
| `skills/no-comments/references/comment-sicko.md` | Mirror, a copy | Any harness that does not register the subagent. | The same prompt, where a standalone install can reach it. |
| `docs/harness/claude-code.md` | Upstream | Agents in Claude Code. | Cursor's adapter. |
| `docs/harness/claude-cowork.md`, `codex.md`, `antigravity.md` | Mirror | Agents in that harness. | This mirror's adapters. |
| `automations/` | Upstream | Cursor only. | Cursor Automations. |
| `assets/logo.png` | Upstream | Cursor's manifest (docs). Codex's metadata file (ran). | The plugin logo. |
| `docs/platforms/` | Mirror | Maintainers. | These pages. |
| `mirror-assets/packaging-check.py` | Mirror | Maintainers. | Fails when a mirror packaging file disagrees with the root manifest, or when a change did not raise the mirror revision. |

## Which manifest each harness reads

| Harness | Manifest, in the order it looks | Basis |
| --- | --- | --- |
| Cursor | `.cursor-plugin/plugin.json`. | docs |
| Claude Code | `.claude-plugin/plugin.json`. It took the version from this file and not from the root manifest. | ran |
| Codex | The root `plugin.json` when it declares an Agent Plugins schema. Codex then applies `.codex-plugin/plugin.json` on top, unless the root manifest has its own `extensions.com.openai` block. Without such a root manifest, it looks for `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, then `.cursor-plugin/plugin.json`. | source, ran |
| Antigravity | The root `plugin.json`, or `.antigravity-plugin/plugin.json`. | repo |
| Grok Build | The root `plugin.json`, then `.grok-plugin/plugin.json`, `.claude-plugin/plugin.json`, then `.cursor-plugin/plugin.json`. A manifest is optional. | ran, docs |

## Which marketplace file each harness reads

| Harness | Marketplace file, in the order it looks | Basis |
| --- | --- | --- |
| Cursor | `.cursor-plugin/marketplace.json` in `cursor/plugins`. This mirror ships none. | docs |
| Claude Code | `.claude-plugin/marketplace.json`. | ran |
| Codex | `.agents/plugins/marketplace.json`, `.agents/plugins/api_marketplace.json`, `.claude-plugin/marketplace.json`, then `.cursor-plugin/marketplace.json`. It uses the first one that exists. OpenAI's guide calls the Claude file "legacy-compatible". | source, docs |
| Grok Build | `.grok-plugin/marketplace.json`, then the `.claude-plugin/` equivalent. | docs, ran |
| Antigravity | None. It installs a plugin from a URL. | repo |

pstack ships the first file in each of the three lists.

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
| Version | `version` in the root `plugin.json`, which Cursor bumps. | Codex and Grok Build read it there (ran). Claude Code reads `.claude-plugin/plugin.json` (ran), which holds the same version plus a mirror revision, such as `0.15.51+mirror.1`. |

The skill prefix follows from the plugin name: `/pstack:<name>` in Claude Code and Antigravity, and `$pstack:<name>` in Codex. Grok Build shows `/<name>`, and `/pstack:<name>` when a name is ambiguous (docs).

## Where an install lands

Claude Code, Codex, and Grok Build each copy the whole repository, so `docs/harness/` is on disk beside the skills (ran). The Harness section of poteto-mode relies on that, because it points to an adapter by a relative path.

| Harness | Folder | Basis |
| --- | --- | --- |
| Claude Code | `~/.claude/plugins/cache/pstack/pstack/<version>/` | ran |
| Codex | `~/.codex/plugins/cache/pstack/pstack/<version>/` | ran |
| Grok Build | `~/.grok/installed-plugins/pstack-<hash>/` | ran |
| Antigravity | `~/.gemini/config/plugins/`, or `.agents/plugins/` in one workspace. | repo |

## How an install picks up a change

| Harness | Update | Basis |
| --- | --- | --- |
| Claude Code | `claude plugin marketplace update pstack`, then `claude plugin update pstack@pstack`. The update installs new files only when `version` in `.claude-plugin/plugin.json` differs from the installed version. A new commit with the same version changed nothing in the installed copy. | ran |
| Codex | `codex plugin marketplace upgrade pstack`. It refreshed the installed files between two commits with the same `version`. The same command moved an install to the native marketplace file. | ran |
| Grok Build | `grok plugin update pstack`. Plugins also update at session start unless a policy turns that off. | docs |
| Antigravity | Not collected. | |

Cursor sets the version. So a change that only this mirror makes, such as a new adapter, reaches a Codex install on its next upgrade. Without help, the same change would wait for Cursor's next version before it reached a Claude Code install. The mirror revision closes that gap. `.claude-plugin/plugin.json` holds the root version plus `+mirror.<n>`. [`MIRROR.md`](../../MIRROR.md) says when to raise `n`, and `mirror-assets/packaging-check.py` fails when a change did not. A Claude Code install at `0.15.51` updated to `0.15.51+mirror.1` (ran).

Claude Code updates when the two strings differ. It updated to a lower version too (ran). It names the cache folder `0.15.51-mirror.1` (ran).

Two more facts about Claude Code. Auto-update is off for a third-party marketplace unless the user turns it on (repo). A marketplace that a user adds from a local folder is read in place, so an edit there applies at the next session with no update (ran).

## Install a branch

Use these to check a pull request before it merges. Each one installed the branch, not the default branch (ran).

| Harness | Command |
| --- | --- |
| Claude Code | `claude plugin marketplace add netbrah/pstack#<branch>`, then `claude plugin install pstack@pstack` |
| Codex | `codex plugin marketplace add netbrah/pstack --ref <branch>`, then `codex plugin add pstack@pstack` |
| Grok Build | `grok plugin install netbrah/pstack@<branch> --trust` |

Grok Build's marketplace takes `--git-ref <branch>` too. That flag picks the marketplace file only, and the plugin still comes from the default branch (ran).

## Standalone skills

The `skills` CLI copies skill folders and nothing else. A standalone install has no `docs/` folder, so it has no adapter, and no `agents/` folder.

| Harness | `--agent` | Project folder | User folder | Basis |
| --- | --- | --- | --- | --- |
| Claude Code | `claude-code` | `.claude/skills/` | `~/.claude/skills/` | docs |
| Codex | `codex` | `.agents/skills/` | `~/.agents/skills/` | ran |
| Cursor | `cursor` | `.agents/skills/` | `~/.cursor/skills/` | docs |
| Antigravity | `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` | docs |
| Grok Build | `grok` | `.grok/skills/` | `~/.grok/skills/` | ran for the project folder |
| OpenCode | `opencode` | `.agents/skills/` | `~/.config/opencode/skills/` | docs |
| Pi | `pi` | `.agents/skills/` | `~/.agents/skills/` | docs |

The `docs` rows come from [`docs/agents.md` in vercel-labs/skills](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) at commit `d6a9216`. One row disagrees with this repository: the Harness section of poteto-mode names `.pi/skills/` and `~/.pi/agent/skills/` for Pi. Nobody has checked which folders Pi reads.
