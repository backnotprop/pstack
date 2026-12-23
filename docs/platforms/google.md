# Google: Antigravity

Read [the blueprint](./README.md) first for the words and the basis labels.

Checked on 2026-12-12 against this repository only. Nothing on this page was run here. Every `repo` line comes from [`docs/harness/antigravity.md`](../harness/antigravity.md), which a contributor added on 2026-12-05.

## Surfaces

| Surface | Harness | How pstack arrives | Basis |
| --- | --- | --- | --- |
| Antigravity CLI, `agy` | Antigravity | A plugin install from a URL, or the `skills` CLI. | repo |
| Antigravity App | Antigravity | The same. | repo |
| Antigravity IDE | Antigravity | The same. | repo |

## Install

| Step | Command | Basis |
| --- | --- | --- |
| Plugin | `agy plugin install https://github.com/netbrah/pstack` | repo |
| Plugin, by hand | Put the repository in `.agents/plugins/` for one workspace, or in `~/.gemini/config/plugins/` for all. | repo |
| Standalone skills | `npx skills add netbrah/pstack`. Skills land in `.agents/skills/` or `~/.gemini/config/skills/`. | repo, docs |

Antigravity has no marketplace file. It installs one plugin from one URL.

## What Antigravity reads and loads

| Part of pstack | What Antigravity does with it | Basis |
| --- | --- | --- |
| Root `plugin.json` | Reads it as the manifest. It also accepts `.antigravity-plugin/plugin.json`. | repo |
| `skills/` | Loads them as `/pstack:<name>`. | repo |
| `agents/comment-sicko.md` | Registers it as a subagent. | repo |
| `agents/poteto-agent.md` | Skips it, because its `model:` line holds a Cursor slug and not an Antigravity tier. | repo |
| `disable-model-invocation` in `SKILL.md` | Not checked. | |

## Runtime

The adapter is [`docs/harness/antigravity.md`](../harness/antigravity.md). Two facts shape it (repo):

- The subagent tool takes one of four model tiers, not a model name. So a per-role model becomes a tier, and a panel cannot promise different vendors.
- Antigravity has its own `/swarm` command. A standalone install of pstack's `swarm` skill collides with it, and a plugin install does not.

## Done

- The adapter, with a pointer from the Harness section of poteto-mode.
- The install line in `README.md`.

## Options not taken

| Option | Adds | State |
| --- | --- | --- |
| Run the adapter's claims again | Trust in this page. Nobody on this mirror has run Antigravity. | Untested. |
| A `poteto-agent` that Antigravity accepts | The subagent as a real type. It needs a copy of the file with a valid tier. | Untested. |
| `.antigravity-plugin/plugin.json` | Only fields that the root manifest cannot hold, if Antigravity has any. | Unknown. |

## Open questions

- How does Antigravity treat `disable-model-invocation`? Codex needed a second file for it.
- How does an installed plugin update?
- Does a plugin install carry `docs/`, so that the adapter is on disk?
- This repository has a `.agents/plugins/` folder, which holds Codex's marketplace file. Antigravity looks for workspace plugins in a folder of that name (repo). What does Antigravity do when this repository is the workspace?

## Sources

| Source | Used for | Opened |
| --- | --- | --- |
| [`docs/harness/antigravity.md`](../harness/antigravity.md) | Every `repo` line. | Yes. |
| [vercel-labs/skills, `docs/agents.md`](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) | Where standalone skills land. | Yes, at `d6a9216`. |
| [Antigravity's skills documentation](https://antigravity.google/docs/skills) | Skills in Antigravity. | No. `vercel-labs/skills` names it. |

No official Antigravity repository turned up in a search of Google's GitHub organizations. Google DeepMind sits on the steering committee of the Agent Plugins specification (docs), which fits a harness that reads the root `plugin.json`.
