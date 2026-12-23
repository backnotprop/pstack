# Anthropic: Claude Code and Claude

Read [the blueprint](./README.md) first for the words and the basis labels.

Checked on 2026-12-22 with Claude Code 2.1.355 in isolated throwaway home directories (live model turns routed through `claude-xai-shim` on `grok-4.7`), building on earlier 2026-12-12 checks on 2.1.341. Validation (`--strict`), marketplace install and update, `claude plugin details`, and live `claude -p` turns (work-gated `SessionStart`, dual opt-outs, `--resume` non-duplication, `/pstack:setup-pstack`, `/pstack:poteto-mode` idempotency, `Agent` worktree fan-out, `--effort ultracode` `Workflow` execution with zero child `SessionStart` firings, and causal `CLAUDE_CODE_SUBAGENT_MODEL` preservation with negative control) all ran (ran). Nothing was run in the desktop app or on claude.ai.

## Surfaces

| Surface | Harness | How pstack arrives | Adapter | Basis |
| --- | --- | --- | --- | --- |
| Claude Code in a terminal | Claude Code | The `pstack` marketplace, or the `skills` CLI. | `claude-code.md` | ran |
| Claude desktop app, Code tab | Claude Code | As in a terminal. | `claude-code.md` | repo, docs |
| Claude desktop app, Cowork | Claude Code with other tools | Plugins from the claude.ai account. Runs plugin hooks. | `claude-code.md`, then `claude-cowork.md` | repo, docs |
| Cloud session at claude.ai/code | Claude Code | Plugins from the claude.ai account. | `claude-code.md`, with the model rule as in Cowork | repo |
| Chat | None | Plugins do not run in Chat. Hooks are ignored without failing load. | None | repo, docs |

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
| Check manifests and hooks | `claude plugin validate .` and `claude plugin validate --strict .` (or via `npx -y @anthropic-ai/claude-code`) | ran |

The plugin lands in `~/.claude/plugins/cache/pstack/pstack/<version>/`. Claude Code copies the whole repository, so both adapters and `scripts/session-start.mjs` are on disk (ran). The slash forms follow the forms that Anthropic's own repositories give for their marketplaces (docs).

An update needs a new version. `claude plugin update` installed new files only when `version` in `.claude-plugin/plugin.json` differed from the installed version. A new commit with the same version changed nothing in the installed copy (ran). That is why the version carries [a mirror revision](#the-mirror-revision).

## What Claude Code reads and loads

| Part of pstack | What Claude Code does with it | Basis |
| --- | --- | --- |
| `.claude-plugin/marketplace.json` | Reads it as the marketplace `pstack`, with one plugin at `./`. | ran |
| `.claude-plugin/plugin.json` | Reads it as the manifest, takes the version (`0.15.51+mirror.2`), and loads `"hooks": "./hooks/claude-hooks.json"`. Must not copy `extensions` from root `plugin.json` because `--strict` rejects unknown field `extensions`. | ran |
| `hooks/claude-hooks.json`, `scripts/session-start.mjs` | Loads 1 `SessionStart` hook (`claude plugin details` shows `Hooks (1)  SessionStart`) and runs it on `claude --init-only`. | ran |
| `skills/` | Finds all 60. A session shows them as `/pstack:<name>`. | ran, repo |
| `agents/` | Finds both subagents. A session names them `pstack:poteto-agent` and `pstack:comment-sicko`. | ran, repo |
| `disable-model-invocation` in `SKILL.md` | Honors it. The `Skill` tool refuses those skills, so the adapter tells the agent to read the file. | repo |
| The `model:` line in `agents/poteto-agent.md` | This mirror drops the `model:` line completely (matching `backnotprop/pstack` commit `43ce07f`). Neither `agents/poteto-agent.md` nor `agents/comment-sicko.md` carries a `model:` key, because frontmatter `model: inherit` overrides `CLAUDE_CODE_SUBAGENT_MODEL` in Claude Code. Omitting it preserves `CLAUDE_CODE_SUBAGENT_MODEL` when `model` is omitted on an `Agent` call (such as `inherit-parent` roles), while explicit per-call `model` and `effort` still apply. | docs, repo |
| Root `plugin.json`, `.cursor-plugin/` | Not its manifest. A new version in `.claude-plugin/plugin.json` alone was enough for an update. `extensions.com.openai` in root `plugin.json` is ignored cleanly. | ran |
| `docs/`, `README.md`, `scripts/` | Copies them with the plugin, so the adapters and hook script are on disk. | ran |
| `.agents/`, `.antigravity-plugin/`, `.grok-plugin/`, root `hooks.json`, `hooks/codex-hooks.json` | Ignores them. `claude plugin validate --strict` and install pass with zero warnings. | ran |

`claude plugin details pstack@pstack` projects about 3,600 tokens that pstack adds to every session (ran). The projection counts a share for each of the 60 skills, the 45 explicit-only ones included. Live model catalog filtering in Claude Code is untested.

## Runtime

Two adapters cover Claude:

- [`docs/harness/claude-code.md`](../harness/claude-code.md) is Cursor's with one mirror bug fix updating the `poteto-agent` `model:` row now that `agents/poteto-agent.md` omits `model:`.
- [`docs/harness/claude-cowork.md`](../harness/claude-cowork.md) is this mirror's. It lists what differs in Cowork: the shell tool, blocked background subagents, and a `~/.claude` folder that Cowork does not read, so the model rule never loads.

When running Claude Code through a single-model proxy such as `clxai` (`claude-xai-shim`), `grok.settings.json` aliases `opus`, `sonnet`, `haiku`, and `CLAUDE_CODE_SUBAGENT_MODEL` to `grok-4.7` and leaves `fable` unmapped, while the shim rejects any model outside `ALLOWED_MODELS` (source). Replace `fable high` with `inherit-parent` or `opus <effort>` in `/setup-pstack` under a single-model proxy so subagent calls are not rejected.

The Harness section of poteto-mode points to both, and `scripts/session-start.mjs` points Claude directly to `docs/harness/claude-code.md` (and `docs/harness/claude-cowork.md` when `mcp__workspace__bash` is active). The relative path in poteto-mode resolves in an installed copy (ran). A standalone install has no `docs/` folder and no hook, so the agent there keeps to the short mappings in that section.

## Agent-callable and user-only capabilities

| Capability | Who can start it | Notes | Basis |
| --- | --- | --- | --- |
| `Agent` tool (model alias, `effort`, `isolation: "worktree"`), fork, `SendMessage`, `TaskStop` | Agent-callable. | Standard subagent execution. Passing `isolation: "worktree"` isolates parallel writers. | docs |
| Named teammates (Agent Teams) | Agent-callable by the lead only when `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` is set in an interactive session. | When `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` is active, any `Agent` call that passes `name` without `isolation` promotes the subagent into a persistent teammate (and tmux or iTerm2 split pane) instead of a regular subagent. Upstream `docs/harness/claude-code.md` maps `environment: "cloud"` to `isolation: "worktree"`, while local `poteto-agent`, `comment-sicko`, and read-only `Explore` calls omit `isolation`, so teams-enabled sessions should avoid naming local non-isolated subagents unless a teammate is intended. Split-pane teammates launch as separate `claude` instances. | docs |
| `Workflow` tool | Agent-callable with explicit user or skill opt-in, or encouraged automatically under Ultracode. | Fixed-stage workflow execution with `pipeline()`. Unavailable in Cowork. | docs |
| `ProposeGoal`, `PauseGoal`, `GetGoal` | Agent-callable (`ProposeGoal` asks the user by default). | Goal proposal, pause, and inspection. | docs |
| `/effort ultracode` and the `ultracode` keyword | User-only (typed interactively). The keyword is ignored in `-p`, and `--effort ultracode` can be plan-gated. | Turns on Ultracode workflow mode. | docs |
| `/goal` set and clear, `/code-review ultra`, Plan mode, `/workflows`, `/subtask`, `/loop`, enabling Agent Teams | User-only. | Requires an explicit user slash command, mode toggle, claude.ai billing sign-in, or env flag. | docs |

## pstack skill to native feature mapping

| pstack skill or playbook | Claude Code mapping | Notes | Basis |
| --- | --- | --- | --- |
| `swarm` | `Agent` fan-out with `isolation: "worktree"` per writer. | With Ultracode, `Workflow` `pipeline()` maps cleanly to independent slots. | docs |
| `arena` | `Agent` fan-out with `fable` and `opus` aliases and `effort`. | Skip the cross-vendor judge when only Anthropic models ran. Keep Phases D and E in the lead, and never use Agent Teams because peer messages break independence. | docs |
| `interrogate` | Parallel `Agent` reviewers, or with Ultracode a review-then-verify `Workflow`. | Review-then-verify matches the `Workflow` tool's canonical pattern. | docs |
| `architect`, `blast-radius` | Single thread, escalating to `arena` when broad or contested. | Keep single-thread reasoning until fan-out is earned. | docs |
| `figure-it-out` | Map the Phase A exit predicate to `ProposeGoal`. | With Ultracode, run each stage as its own `Workflow` because a running workflow accepts no midway input. | docs |
| `feature`, `bug-fix`, `perf-issue`, `refactoring`, `hillclimb` | One fresh `pstack:poteto-agent` per round via `Agent` (`model` alias and `effort`). | Under Ultracode, `hillclimb` fits a loop-until-check `Workflow`. | docs |
| `eval` | `Agent` or `Workflow` pipeline across cells. | Keep each trial isolated. | docs |
| `autonomous-run` | Ask the user to start `/loop` or use `ProposeGoal`. | `/loop` is user-only in Claude Code. | docs |
| `autopilot-full`, `autopilot-stack` | Background `Agent` owners with `isolation: "worktree"`, resumed with `SendMessage` only under the checkout exception. | Independent verification runs on fresh agents. | docs |
| `multi-phase-plan` | Suggest Plan mode. | Read-only planning before code edits. | docs |

## Done

- `.claude-plugin/plugin.json` (`0.15.51+mirror.2`, `"hooks": "./hooks/claude-hooks.json"`) and `.claude-plugin/marketplace.json`.
- [`hooks/claude-hooks.json`](../../hooks/claude-hooks.json) and shared [`scripts/session-start.mjs`](../../scripts/session-start.mjs) for work-gated poteto-mode activation on `SessionStart` with dual opt-out (`PSTACK_DISABLE_SESSION_HOOK` and `~/.agents/pstack-session-hook-off`).
- Dropped `model:` line in [`agents/poteto-agent.md`](../../agents/poteto-agent.md) (matching `backnotprop/pstack` commit `43ce07f`), preserving `CLAUDE_CODE_SUBAGENT_MODEL`.
- A mirror revision on the version in `.claude-plugin/plugin.json`.
- A step in `MIRROR.md` that sets that version after a sync, then runs the validator.
- The Cowork adapter.
- Pointers to both adapters in the Harness section of poteto-mode.
- Install and update lines in `README.md`.

## The SessionStart hook

[`.claude-plugin/plugin.json`](../../.claude-plugin/plugin.json) points `"hooks"` to [`./hooks/claude-hooks.json`](../../hooks/claude-hooks.json) instead of shipping `hooks/hooks.json`. That avoids the 4-way `hooks/hooks.json` collision across Cursor, Grok Build, Claude Code, and Antigravity while passing `claude plugin validate --strict` with zero warnings (ran).

- **Wrapped schema and exec form.** `hooks/claude-hooks.json` wraps events in `{"hooks": {"SessionStart": [...]}}` and uses exec form (`"command": "node"`, `"args": ["${CLAUDE_PLUGIN_ROOT}/scripts/session-start.mjs", "--harness", "claude"]`, `"timeout": 10`). Exec form passes `--strict`, works on Windows without Git Bash, and handles spaces in plugin paths (ran).
- **Matcher `"startup|clear|compact"` and delegate guards.** Injects on fresh sessions, `/clear`, and post-compaction while skipping `resume` and `fork`, because Claude Code persists prior `SessionStart` context in the transcript and replays it on resume and fork (docs). Subagents spawned with `Agent` fire `SubagentStart`, not `SessionStart` (docs). `scripts/session-start.mjs` also skips `SessionStart` structurally when `agent_type` is `pstack:poteto-agent` or `pstack:comment-sicko`, and opens the injected note with a guard for spawned workers, split-pane teammates (which run as separate `claude` sessions), and workflow agents.
- **Work-gated payload under the 10,000-character stdout cap.** On Claude Code 2.1.355, emitting `skills/poteto-mode/SKILL.md` (15.7 KB) verbatim exceeded the 10,000-character cap and spilled to a 2,000-character preview file (ran). `scripts/session-start.mjs` prints `Plugin root: <pluginRoot>` once and uses relative paths after it, keeping the `hookSpecificOutput.additionalContext` payload under 1,000 characters even on 133-character spaced cache paths (793 characters at the repo root and 975 characters on a 133-character spaced path) (ran). It gates reading `skills/poteto-mode/SKILL.md`, `docs/harness/claude-code.md`, and (when `mcp__workspace__bash` is active) `docs/harness/claude-cowork.md` on the first tool call, skips a file only if its full text is already in context, tells a non-worker to stay single-agent on casual prompts and follow the adapter before spawning agents, workflows, or swarms, and requires starting every subagent prompt with `Read <pluginRoot>/skills/poteto-mode/worker.md before anything else.`.
- **Strict fail-open I/O.** Missing or unknown `--harness` flags, empty or TTY stdin, malformed JSON, and non-object JSON all emit `{}` and exit `0` (ran).
- **Cowork and claude.ai compatibility.** Cowork loads and runs plugin hooks and rejects plugins with a top-level `bin/` directory, so the hook script lives in `scripts/` (docs). claude.ai Chat ignores hooks without failing load (docs).
- **Dual opt-out and macOS GUI `node` `PATH`.** Set `PSTACK_DISABLE_SESSION_HOOK=1` (or `true`, case-insensitive, while `0` and `false` keep the hook active) in the environment, or create `~/.agents/pstack-session-hook-off` for GUI apps launched from the macOS Dock or Spotlight that do not inherit shell env vars. `/poteto-mode` remains the single manual slash skill. On macOS, Claude Desktop launched from the Dock inherits launchd's minimal `PATH`, so users whose `node` comes only from `nvm` or another shell-managed version manager need `node` on launchd's `PATH` or symlinked at `/usr/local/bin/node` or `/opt/homebrew/bin/node`. Otherwise the hook exits 127 and fails open silently (untested in Desktop).

## The mirror revision

Claude Code installs an update only when the version string changes, and Cursor sets that string. Without help, a change that only this mirror makes would wait for Cursor's next version.

So the version in `.claude-plugin/plugin.json` is the root version plus `+mirror.<n>`, currently `0.15.51+mirror.2`. A sync that brings a new root version sets `n` to 1. Any other change that an install should get raises `n` by one. [`MIRROR.md`](../../MIRROR.md) has both rules.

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

Cursor does not install its raw `pstack/` folder in Claude Code. It installs a generated copy, and its script adds a line to each skill that uses Cursor names. See [Cursor](./cursor.md). This mirror installs the skills as they are, and reaches the adapter through the `SessionStart` hook and poteto-mode.

- **Adds.** Every skill points to the adapter even when automatic activation is disabled (`PSTACK_DISABLE_SESSION_HOOK=1` or `~/.agents/pstack-session-hook-off`) and the user skips poteto-mode.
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

- Does a live session keep the 45 explicit-only skills out of the model's list? The projection above counts them.
- How does a claude.ai account add a GitHub marketplace, and does Cowork then list pstack and execute `hooks/claude-hooks.json` (untested)?
- Do the Cowork rows hold in a live session (untested)?

## Sources

| Source | Used for | Opened |
| --- | --- | --- |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | The plugin layout, the immutable name, the directory, the install command. | Yes, at `c976f69`. |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | The layout that this mirror's manifests copy, and the `claude plugin` commands. | Yes, at `ac1fedc`. |
| [`@anthropic-ai/claude-code` on npm](https://www.npmjs.com/package/@anthropic-ai/claude-code) | The CLI that ran the install, update, `--strict` validation, and `--init-only` hook probes. | Yes, versions 2.1.341 and 2.1.355. |
| [Hooks](https://code.claude.com/docs/en/hooks) | `SessionStart` schema, matchers, `agent_type`, `additionalContext`, subagents, resume replay. | Local snapshot, read on 2026-12-22. |
| [Subagents, Agent Teams, and Workflows](https://code.claude.com/docs/en/sub-agents) (`sub-agents.md`, `agent-teams.md`, `workflows.md`) | `CLAUDE_CODE_SUBAGENT_MODEL` precedence, `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` named-`Agent` promotion caveat, split-pane teammates, `Workflow` opt-in. | Local snapshot, read on 2026-12-22. |
| [Plugins](https://code.claude.com/docs/en/plugins) (`manifest-reference`, `components`) | `"hooks"` manifest field, exec form, `CLAUDE_PLUGIN_ROOT`, Cowork and `bin/` constraints. | Local snapshot, read on 2026-12-22. |
| [Plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces) | The marketplace file. | No. `claude-plugins-official` names it. |
| [Skills](https://code.claude.com/docs/en/skills) | Claude Code's skill documentation. | No. `vercel-labs/skills` names it. |
| [claude.ai/plugins](https://claude.ai/plugins), [claude.ai/directory/manage](https://claude.ai/directory/manage) | The directory and its submission page. | No. `claude-plugins-official` names it. |
| [claude.com/plugins](https://claude.com/plugins/) | Where Cowork installs plugins. | No. `knowledge-work-plugins` names it. |
