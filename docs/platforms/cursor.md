# Cursor: the origin

Read [the blueprint](./README.md) first for the words and the basis labels.

Checked on 2026-12-11 against [cursor/plugins](https://github.com/cursor/plugins) at commit `69cc683`. Nothing here was run in Cursor.

pstack is native in Cursor. Its skills use Cursor's tool names, so Cursor needs no adapter. This page records what Cursor ships, because every other provider page is a translation of it.

## Where pstack lives upstream

| Part | Location in `cursor/plugins` | Basis |
| --- | --- | --- |
| The plugin | `pstack/` | docs |
| Cursor's manifest | `pstack/.cursor-plugin/plugin.json`. It names `./skills/` and `./agents/`, a logo, a category, and tags. | docs |
| The portable manifest | `pstack/plugin.json`, with the Agent Plugins schema. | docs |
| Cursor's marketplace | `.cursor-plugin/marketplace.json` at the repository root. Its name is `cursor-plugins`. Each entry has `name`, `source`, and `description`. | docs |
| The install | `/add-plugin pstack` in Cursor. | repo |

A sync copies `pstack/` to the `upstream` branch of this mirror, and a merge brings it to `main`. See [`MIRROR.md`](../../MIRROR.md).

## How Cursor ships pstack to Claude Code

Cursor does not install `pstack/` in Claude Code as it is. It installs a generated copy (docs):

- `scripts/generate-pstack-harness-trees.mjs` writes `harness/pstack/claude-code/`. The copy holds the skills, the subagents, the guide, the adapter, and the README.
- The script adds one line after the title of each skill that uses a Cursor name: read the Claude Code adapter once per session.
- The script fails when a skill uses a Cursor name that the adapter has no row for. Its list of names is the `TERMS` array in that script.
- The script fails in CI when the copy is stale.
- A second marketplace file, `.claude-plugin/marketplace.json` at the repository root, lists that copy for Claude Code.

This mirror takes another road. It installs the raw repository in each harness, reaches the adapter through the Harness section of poteto-mode, and ships per-harness `SessionStart` hooks in Antigravity, Claude Code, and Codex to load poteto-mode and the active adapter automatically. The two remaining pieces from Cursor's pipeline are open options on the [Anthropic](./anthropic.md#options-not-taken) and [OpenAI](./openai.md#options-not-taken) pages, namely the per-skill pointer line and the missing-term check.

## Plugin hooks and why pstack omits `hooks/hooks.json`

When `.cursor-plugin/plugin.json` omits `"hooks"`, Cursor auto-discovers `hooks/hooks.json` using flat camelCase `{"hooks": {"sessionStart": [{"command": "..."}]}}` with top-level snake_case `{"additional_context": "..."}` stdout (docs).

- Shipping a Claude Code or Codex nested `SessionStart` file at `hooks/hooks.json` would collide with Cursor's auto-discovery (docs).
- Shipping a Cursor flat `sessionStart` file at `hooks/hooks.json` fails Grok Build runtime parsing and Claude Code validation (ran).
- Therefore this mirror deliberately omits `hooks/hooks.json` and leaves upstream `.cursor-plugin/plugin.json` untouched because Cursor is upstream-owned and untested on this machine.
- Per-harness hook manifests (`hooks.json`, `hooks/claude-hooks.json`, `hooks/codex-hooks.json`), `.antigravity-plugin/plugin.json`, and `extensions.com.openai` in root `plugin.json` do not collide with Cursor, because Agent Plugins 1.0.0 ignores unknown `extensions` namespaces and does not load root `hooks.json` (docs). Dropping the `model:` line in `agents/poteto-agent.md` matches `backnotprop/pstack` commit `43ce07f` and leaves normal Cursor runs unchanged because `poteto-mode` passes an explicit model on every `Task` call.

## What only Cursor has

A skill can name these. Each adapter says what to do without them.

| Cursor feature | Where pstack uses it | Elsewhere |
| --- | --- | --- |
| Cursor Automations | `automations/`, and the `make-bot-ui` skill. | Skipped. |
| Bugbot | Review triage in the Babysit playbook of poteto-mode. | Its comments are ordinary review threads. |
| Cloud agents | `environment: "cloud"` in `swarm` and poteto-mode. | A git worktree on the same machine. |
| A built-in PR tool | The "Opening a PR" playbook of poteto-mode. | The forge command, such as `gh pr create`. |
| `cursor-team-kit` | `deslop`, `control-cli`, and `control-ui`. | The fallbacks in the Harness section of poteto-mode. |
| `create-skill` | `automate-me` and the skill-authoring playbook. | The harness's own skill writer, or the Agent Skills format. |
| `.mdc` rules | The model settings file that `setup-pstack` writes. | A settings file that the adapter names. |
| Model slugs with the effort in the name | Every default model. | A model and a separate effort, as the adapter says. |

## Links between Cursor and the other providers

- Cursor sits on the steering committee of the Agent Plugins specification (docs). That is why `pstack/plugin.json` is portable, and why Codex, Grok Build, and Antigravity can read it.
- Codex falls back to `.cursor-plugin/plugin.json` and `.cursor-plugin/marketplace.json` when it finds nothing better (source).
- Grok Build falls back to `.cursor-plugin/plugin.json` too (ran). It also reads Cursor's skill, rule, and MCP folders on the same machine (docs). See [xAI](./xai.md).
- One skill, `make-bot-ui`, is for Grok Bot users (repo).

## Sources

| Source | Used for | Opened |
| --- | --- | --- |
| [cursor/plugins](https://github.com/cursor/plugins) | The plugin, both manifests, the marketplace, and the generator. | Yes, at `69cc683`. |
| [Cursor's skills documentation](https://cursor.com/docs/context/skills) | Skills in Cursor. | No. `vercel-labs/skills` names it. |
