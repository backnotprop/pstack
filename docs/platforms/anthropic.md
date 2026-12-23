# Anthropic: Claude Code and Claude

Read [the blueprint](./README.md) first for the words and the basis labels.

Checked on 2026-12-12 with Claude Code 2.1.341 in a throwaway home directory, with no login. So the install and the update ran, and no line here covers a live turn. Nothing was run in the desktop app or on claude.ai.

## Surfaces

| Surface | Harness | How pstack arrives | Adapter | Basis |
| --- | --- | --- | --- | --- |
| Claude Code in a terminal | Claude Code | The `pstack` marketplace, or the `skills` CLI. | `claude-code.md` | ran |
| Claude desktop app, Code tab | Claude Code | As in a terminal. | `claude-code.md` | repo |
| Claude desktop app, Cowork | Claude Code with other tools | Plugins from the claude.ai account. | `claude-code.md`, then `claude-cowork.md` | repo |
| Cloud session at claude.ai/code | Claude Code | Plugins from the claude.ai account. | `claude-code.md`, with the model rule as in Cowork | repo |
| Chat | None | Plugins do not run in Chat. | None | repo |

The `repo` rows rest on [`docs/harness/claude-cowork.md`](../harness/claude-cowork.md). That page was written from a reading of the desktop app's code, not from a live session.

## Install, update, validate

| Step | Command | Basis |
| --- | --- | --- |
| Add the marketplace | `claude plugin marketplace add netbrah/pstack` | ran |
| Install | `claude plugin install pstack@pstack` | ran |
| List what loaded | `claude plugin details pstack@pstack` | ran |
| Update | `claude plugin marketplace update pstack`, then `claude plugin update pstack@pstack` | ran |
| The same inside a session | `/plugin marketplace add netbrah/pstack`, then `/plugin install pstack@pstack` | docs |
| claude.ai and Cowork | Add `netbrah/pstack` as a marketplace in the plugin settings, then install `pstack`. | untested |
| A marketplace that claude.ai hosts for the account | `claude plugin marketplace add --claudeai <name>` | docs, from the command's help text |
| Standalone skills | `npx skills add netbrah/pstack` | docs |
| Check both manifests | `npx -y @anthropic-ai/claude-code plugin validate .` | ran |

The plugin lands in `~/.claude/plugins/cache/pstack/pstack/<version>/`. Claude Code copies the whole repository, so both adapters are on disk (ran). The slash forms follow the forms that Anthropic's own repositories give for their marketplaces (docs).

An update needs a new version. `claude plugin update` installed new files only when `version` in `.claude-plugin/plugin.json` differed from the installed version. A new commit with the same version changed nothing in the installed copy (ran). That is why the version carries [a mirror revision](#the-mirror-revision).

## What Claude Code reads and loads

| Part of pstack | What Claude Code does with it | Basis |
| --- | --- | --- |
| `.claude-plugin/marketplace.json` | Reads it as the marketplace `pstack`, with one plugin at `./`. | ran |
| `.claude-plugin/plugin.json` | Reads it as the manifest, and takes the version from it, such as `0.15.51+mirror.1`. | ran |
| `skills/` | Finds all 60. A session shows them as `/pstack:<name>`. | ran, repo |
| `agents/` | Finds both subagents. A session names them `pstack:poteto-agent` and `pstack:comment-sicko`. | ran, repo |
| `disable-model-invocation` in `SKILL.md` | Honors it. The `Skill` tool refuses those skills, so the adapter tells the agent to read the file. | repo |
| The `model:` line in `agents/poteto-agent.md` | It holds a Cursor slug. The adapter passes `model` and `effort` on each call. | repo |
| Root `plugin.json`, `.cursor-plugin/` | Not its manifest. A new version in `.claude-plugin/plugin.json` alone was enough for an update. | ran |
| `docs/`, `README.md` | Copies them with the plugin, so the adapters are on disk. | ran |
| `.agents/`, `.codex-plugin/`, `.grok-plugin/` | Ignores them. The validator and an install pass with them in place. | ran |

`claude plugin details pstack@pstack` projects about 3,600 tokens that pstack adds to every session (ran). The projection counts a share for each of the 60 skills, the 59 explicit-only ones included. Nobody has checked a live session against it.

## Runtime

Two adapters cover Claude:

- [`docs/harness/claude-code.md`](../harness/claude-code.md) is Cursor's. A sync brings its changes.
- [`docs/harness/claude-cowork.md`](../harness/claude-cowork.md) is this mirror's. It lists what differs in Cowork: the shell tool, blocked background subagents, and a `~/.claude` folder that Cowork does not read, so the model rule never loads.

The Harness section of poteto-mode points to both. Its pointer to `claude-code.md` is a path relative to the skill, and that path resolves in an installed copy (ran). A standalone install has no `docs/` folder, so the agent there keeps to the short mappings in that section.

## Done

- `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.
- A mirror revision on the version in `.claude-plugin/plugin.json`.
- A step in `MIRROR.md` that sets that version after a sync, then runs the validator.
- The Cowork adapter.
- Pointers to both adapters in the Harness section of poteto-mode.
- Install and update lines in `README.md`.

## The mirror revision

Claude Code installs an update only when the version string changes, and Cursor sets that string. Without help, a change that only this mirror makes would wait for Cursor's next version.

So the version in `.claude-plugin/plugin.json` is the root version plus `+mirror.<n>`. A sync that brings a new root version sets `n` to 1. Any other change that an install should get raises `n` by one. [`MIRROR.md`](../../MIRROR.md) has both rules.

- **Costs.** The Claude version no longer equals the root manifest. Codex and Grok Build read the root manifest, so one commit shows two version strings. Someone has to raise `n`. `mirror-assets/packaging-check.py` fails when a change did not.
- **Tested.** An install at `0.15.51` updated to `0.15.51+mirror.1` (ran). The validator passes such a version (ran). Claude Code updates when the string differs, also to a lower one (ran).

## Options not taken

| Option | Adds | State |
| --- | --- | --- |
| [A pointer line in every skill](#a-pointer-line-in-every-skill) | The adapter for every skill, as Cursor ships it. | Untested. |
| [A URL source in the marketplace entry](#a-url-source-in-the-marketplace-entry) | One marketplace file for Claude Code and Grok Build. | Ran. Not taken. |
| [No version in the manifest](#no-version-in-the-manifest) | Every commit counts as an update, with no revision to raise. | Ran. Not taken. |
| [The Claude directory](#the-claude-directory) | An install with no marketplace step, on every Claude surface. | Not ours. |
| [A model rule for Cowork](#a-model-rule-for-cowork) | Per-role models in Cowork. | No route known. |

### A pointer line in every skill

Cursor does not install its raw `pstack/` folder in Claude Code. It installs a generated copy, and its script adds a line to each skill that uses Cursor names. See [Cursor](./cursor.md). This mirror installs the skills as they are, and points to the adapter from poteto-mode only.

- **Adds.** Every skill points to the adapter, also when the user never opens poteto-mode.
- **Costs.** A generator, a check that fails when the copy is stale, and a second tree of skills.
- **Tested.** No.

### A URL source in the marketplace entry

Grok Build rejects a plugin at the marketplace root, so it has its own file, `.grok-plugin/marketplace.json`, with a URL source. The same source in `.claude-plugin/marketplace.json` would let one file serve both harnesses.

- **Adds.** One marketplace file less.
- **Costs.** Claude Code would install the default branch of `netbrah/pstack` also when the marketplace comes from a branch, a fork, or a local checkout. Nobody knows how claude.ai treats a URL source.
- **Tested.** Claude Code installed from such an entry (ran). See [Packaging](./packaging.md#one-marketplace-file-for-each-harness).

### No version in the manifest

Without `version` in `.claude-plugin/plugin.json`, Claude Code uses the commit as the version, such as `f70238d85c32`. Each new commit then counts as an update (ran).

- **Adds.** No revision to raise, and no version to set after a sync.
- **Costs.** The validator warns that the manifest has no version (ran). A user sees a commit and not `0.15.51`. Nobody knows how claude.ai shows a plugin with no version.
- **Tested.** Install and update, in Claude Code only (ran).

### The Claude directory

Anthropic serves plugins to all its products from a directory, and takes submissions at claude.ai/directory/manage (docs). Claude Code lists that directory as a built-in marketplace, `anthropic-plugin-directory` (ran). A listed plugin needs no marketplace step. That submission belongs to pstack's author, not to a mirror.

Anthropic also says that the `name` in a marketplace entry is an immutable slug, and that a rename breaks installs (docs). So `pstack` stays `pstack`.

### A model rule for Cowork

`setup-pstack` writes `~/.claude/rules/pstack-models.md`. Cowork does not read `~/.claude`, so the rule never loads there (repo). No other place for the rule is known.

## Open questions

- Does a live turn follow `claude-code.md`? It needs a signed-in Claude Code.
- Does a live session keep the 59 explicit-only skills out of the model's list? The projection above counts them.
- How does a claude.ai account add a GitHub marketplace, and does Cowork then list pstack?
- Do the Cowork rows hold in a live session?

## Sources

| Source | Used for | Opened |
| --- | --- | --- |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | The plugin layout, the immutable name, the directory, the install command. | Yes, at `c976f69`. |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | The layout that this mirror's manifests copy, and the `claude plugin` commands. | Yes, at `ac1fedc`. |
| [`@anthropic-ai/claude-code` on npm](https://www.npmjs.com/package/@anthropic-ai/claude-code) | The CLI that ran the install, the update, and the validator. | Yes, version 2.1.341. |
| [Plugins](https://code.claude.com/docs/en/plugins) | Claude Code's plugin documentation. | No. `claude-plugins-official` names it. |
| [Plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces) | The marketplace file. | No. `claude-plugins-official` names it. |
| [Skills](https://code.claude.com/docs/en/skills) | Claude Code's skill documentation. | No. `vercel-labs/skills` names it. |
| [claude.ai/plugins](https://claude.ai/plugins), [claude.ai/directory/manage](https://claude.ai/directory/manage) | The directory and its submission page. | No. `claude-plugins-official` names them. |
| [claude.com/plugins](https://claude.com/plugins/) | Where Cowork installs plugins. | No. `knowledge-work-plugins` names it. |

The Anthropic sites were not reachable from the machine that ran the checks.
