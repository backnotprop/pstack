# pstack in Codex

pstack skills use Cursor names. In Codex, read this file once per session, then map each Cursor name in a skill with the tables below. `<pstack>` means the folder that holds `skills/` and `docs/`. If a Cursor field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

Install pstack as a plugin or as standalone skills:

- Plugin install. Run `codex plugin marketplace add netbrah/pstack`, then `codex plugin add pstack@pstack`. Codex loads all 60 skills and the `SessionStart` hook declared under `extensions.com.openai` in root `plugin.json`, and ignores the `agents/` folder. Type a skill as `$pstack:<name>` in Codex. In ChatGPT Work, type `@` and pick the skill. The Codex IDE extension does not load plugins.
- Standalone skill install. Run `npx skills add netbrah/pstack` to install skills into `.agents/skills/`, or into `~/.agents/skills/` with `-g`. Type a skill as `$<name>`. This install has no `docs/` folder and no `SessionStart` hook, so it lacks this file. The Harness section of `skills/poteto-mode/SKILL.md` holds the short form.

## SessionStart hook

On a plugin install, root `plugin.json` wires `extensions.com.openai.hooks` to `./hooks/codex-hooks.json`, which runs `node "${PLUGIN_ROOT}/scripts/session-start.mjs" --harness codex` on `startup|clear|compact`. The hook emits a concise `additionalContext` payload and keeps `/poteto-mode` as the single manual skill.

- Work-gated read. The injected note directs you to read `<pstack>/skills/poteto-mode/SKILL.md` and `<pstack>/docs/harness/codex.md` in full before your first tool call on a task (inspecting or editing repo files, running commands, planning, reviewing, or starting an agent), skipping a file only if its full text is already in context, and to start every subagent prompt with `Read <pstack>/skills/poteto-mode/worker.md before anything else.`. Casual questions that need no tool call pay zero file reads, while read-only playbooks activate poteto-mode.
- Trust. Hooks start `untrusted` after `codex plugin add`. All 60 skills still load and run normally while the hook is untrusted. Trust the hook once through `/hooks` in Codex CLI or **Settings > Hooks** in the desktop app, or pass `--dangerously-bypass-hook-trust` for vetted automation. Editing `scripts/session-start.mjs` invalidates trust until you re-approve the hook.
- Subagents and resumes. Subagents fire `SubagentStart` rather than `SessionStart`, and the `startup|clear|compact` matcher plus a script guard skip `resume` and `fork` so Codex does not append duplicate developer messages. The note tells a non-worker to stay single-agent on casual prompts and to follow this adapter before spawning agents, workflows, or swarms, and tells spawned workers to follow their assigned brief.
- Dual opt-out. To turn off automatic activation without revoking trust, set `PSTACK_DISABLE_SESSION_HOOK=1` (or `true`, case-insensitive, while `0` and `false` keep the hook active) in the environment, or create `~/.agents/pstack-session-hook-off`. Use the sentinel file for GUI apps launched from the macOS Dock or Spotlight that do not inherit shell environment variables.
- macOS GUI `node` `PATH`. `hooks/codex-hooks.json` runs `node`. GUI apps launched from the macOS Dock or Spotlight inherit launchd's minimal `PATH`, so users whose `node` comes only from `nvm` or another shell-managed version manager need `node` on launchd's `PATH` or linked at `/usr/local/bin/node` or `/opt/homebrew/bin/node`. Otherwise the hook exits 127 and fails open silently.

## Tools

| Cursor | Codex |
| --- | --- |
| `Task` | `spawn_agent`. See Subagent tools. |
| `AskQuestion` | `request_user_input` or `request_user_input_async`, whichever your session lists. The async tool returns before the user answers, so do no work that depends on the answer until the answer arrives. With neither tool, or in `codex exec`, ask in plain text with numbered options. |
| Open a todolist, or copy steps into the todolist tool | Use `update_plan` if the session offers it. Otherwise keep the list in your reply and update it at each phase. |
| Run another pstack skill (`/name` or "the **name** skill") | Read `<pstack>/skills/<name>/SKILL.md` in the shell and follow it. Codex leaves most pstack skills out of your skill list, so a missing entry does not mean that the skill is absent. When you tell the user to type it, write `$pstack:<name>` for a plugin install or `$<name>` for a standalone install. |
| `/loop` | Codex has no loop command. Wait between checks with the `sleep` tool if the session offers it, or with a timed shell command. |
| `control-cli` | `exec_command` with `tty: true`, then `write_stdin`, if the session offers them. Otherwise use tmux. |
| `create-skill` | Codex's bundled `skill-creator` skill. |
| `Grep`, `Glob` | `rg` in the shell. |

## Subagent tools

In Codex, `spawn_agent` returns before the subagent finishes, and other tools collect the result. Codex has two sets of those tools, and your session gets one of them. Read your tool list. This file names each set after a tool that only that set has.

| Step | `send_input` set | `followup_task` set |
| --- | --- | --- |
| Start a subagent | `spawn_agent` with `message`. Leave `fork_context` unset. Keep the id that the call returns. | `spawn_agent` with `task_name`, `message`, and `fork_turns: "none"`. The task name is the subagent's handle. |
| Get its result | `wait_agent` with the ids that you still wait for. It returns when the first of them finishes. | The final answer arrives as a message. `wait_agent` returns when a message arrives, and it returns no content. |
| Wait for all | Call `wait_agent` again with the other ids until each one has a final status. | Call `wait_agent` again until each subagent has sent its final answer. `list_agents` shows the status of each one. |
| Send more work | `send_input`. For a subagent that you closed, call `resume_agent` first. | `followup_task`. `send_message` adds a note and starts no turn. |
| Stop a subagent | `close_agent`. To redirect it instead, use `send_input` with `interrupt: true`. | `interrupt_agent`. |
| Finish | `close_agent` for each subagent after you have its result. A finished subagent counts toward the limit until you close it. | Nothing to close. |

If your session lists other subagent tools, follow their descriptions and keep these rules. They hold for both sets:

- A pstack step that tells you to spawn, delegate, or fan out is a skill instruction that asks for subagents. Codex spawns only on such a request.
- A subagent starts with only its message, because every pstack brief stands alone. Never fork your history into it.
- Keep fresh subagents as the default for review independence and context hygiene. Steering a running worker (`send_message` or `interrupt_agent` in the `followup_task` set, or `send_input` with `interrupt: true` in the `send_input` set) is not a resume.
- Reuse a finished worker (`followup_task` or `send_input`) only in the cases that `poteto-mode`'s Subagents section names (its checkout, uncommitted changes, or a running process). Never send an author its own verification.
- Wait with a timeout of minutes. A wait that times out is not a failure. Wait again.
- Codex limits how many subagents run at once. Your session states the limit, or `spawn_agent` fails when you reach it. For a larger fan-out, spawn up to the limit, collect, finish, then spawn the next batch. Say that the fan-out ran in batches. The user can raise the limit with `agents.max_concurrent_threads_per_session` in `~/.codex/config.toml`.
- All subagents share your working directory, sandbox, and approvals. Give each subagent that writes its own git worktree or its own output path.
- A subagent can lack `spawn_agent`. It then does each delegated step itself, one after another.

## Subagent fields

| Cursor | Codex |
| --- | --- |
| `subagent_type: generalPurpose` | Omit `agent_type`. |
| `poteto-agent`, `comment-sicko` | Codex does not load a plugin's `agents/` folder. Pass the name as `agent_type` only when `spawn_agent` lists it, which it does when the user has a custom agent of that name. Otherwise omit `agent_type`. For `poteto-agent`, start the message with `Read <pstack>/skills/poteto-mode/worker.md before anything else.`, then `Read <pstack>/skills/poteto-mode/SKILL.md in full, including its Principles section, before any work.` For `comment-sicko`, the message is the text of `<pstack>/skills/no-comments/references/comment-sicko.md`, then the scope. |
| The `model:` line in `poteto-agent`'s file | This mirror drops the `model:` line from `agents/poteto-agent.md`, and Codex never reads `agents/`. Pick the model with the Models table. |
| `readonly: true` | Codex has no read-only subagent. A subagent has your sandbox. So say "do not edit files" in the message, and check `git status` afterward. |
| `readonly: false` | Omit. A subagent has your tools, MCP servers, and sandbox. |
| `environment: "cloud"` | A Codex subagent runs in your working directory. Tell the worker to make a git worktree with `git worktree add` and to work only there. Name the branch or commit that the worker checks out. |
| `environment: "local"` | Omit. |
| `cloud_base_branch: <b>` | Tell the worker to base its worktree on `<b>`. |
| `run_in_background: true` | Omit. `spawn_agent` never blocks. |
| `resume` | `send_input` or `followup_task`. See Subagent tools. Keep fresh subagents as the default, reuse a finished worker only in the cases that `poteto-mode`'s Subagents section names (checkout, uncommitted changes, or a running process), and never send an author its own verification. Steering a running worker is not a resume. |
| `file_attachments` | List the paths in the message. |

## Models

No pstack default slug is a Codex model. A subagent runs on the session's model provider.

| Cursor | Codex |
| --- | --- |
| `claude-<family>-<version>-<effort>[-fast]`, such as `claude-opus-5-5-xhigh` | Omit `model`, so the subagent runs on the session model, and say so. Keep the slug's effort, here `reasoning_effort: "xhigh"`. If Codex rejects the effort, use the nearest lower one that it accepts. Drop `-fast`. |
| A `gemini-*` or other non-Claude slug | The same. Never pass a slug that Codex does not list. |
| `auto` or `inherit-parent` | Omit `model`. |
| The `pstack-models.mdc` rule, `~/.cursor/rules/pstack-models.mdc` | `~/.agents/pstack-models.md`. Codex does not load it, so read it at task start if it exists. If the file or the role's line is missing, use the skill's default slug with the rows above. |
| A role value `<model> <effort>`, such as `gpt-6.2-sol high` | `model: "gpt-6.2-sol"` and `reasoning_effort: "high"`. Pass both. With `model` alone, the subagent runs at that model's default effort. |

- The models that you can pass are the ones that your session lists for `spawn_agent`, or that `list_agent_models` returns, each with its efforts.
- Codex allows a `model` or a `reasoning_effort` only when the user, `AGENTS.md`, or a skill asks for it. A line in the settings file is the user's request. A level that a pstack skill sets for a role is a skill's request.
- In the `followup_task` set, a `model` or a `reasoning_effort` needs `fork_turns: "none"`.
- Panel entries in `arena` or `interrogate` that map to one model give independent runs, not different models. Say so. No Codex model passes arena's other-vendor rule for the judge, so skip that judge and say so.

## setup-pstack

Codex loads no rules folder, so `setup-pstack` writes `~/.agents/pstack-models.md`, and pstack skills read that file. Follow its steps with these changes:

- Detect. The detected models are the ones that your session lists for `spawn_agent`, or that `list_agent_models` returns, each with its reasoning efforts. Write a real model as `<model> <effort>`, such as `gpt-6.2-sol xhigh`. The effort is the last token, so the budget step works as written.
- Defaults. No default slug is a Codex model. Ask the user once which detected model replaces the default slugs, and offer `inherit-parent` as well. Write the chosen model at the effort of each default slug, so `claude-opus-5-5-high-fast` becomes `<model> high`. For `inherit-parent`, write `inherit-parent` for each default slug. A panel role keeps one entry for each default entry, so its count stays.
- Write. Step 5 already covers Codex. Never put the role lines in `AGENTS.md`. The file is outside the workspace, so the write can need approval. See Sandbox.

## Paths

| Cursor | Codex |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.agents/skills/`, `~/.agents/skills/`. Codex also reads `~/.codex/skills/`. |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `~/.codex/plugins/cache/pstack/pstack/<version>/`, which is `<pstack>` for a plugin install. Its manifest is the root `plugin.json`, whose `extensions.com.openai` block supplies Codex metadata, the onboarding skill, and `hooks/codex-hooks.json`. |
| `.cursor/rules/*.mdc`, always-applied rules | `AGENTS.md` in the repository, or `~/.codex/AGENTS.md` for every repository. Codex never reads `.mdc` files. The model rule is the exception. See Models. |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | `<pstack>/<path>` when that file exists. A plugin install has the whole repository. Read the local copy and never fetch it. Give the user the URL when they need a link. |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`. Keep only the files whose first line has `payload.cwd` equal to the workspace path. Codex can compress an older session to `rollout-*.jsonl.zst`. Read that file with `zstd -dc`. |

## Sandbox

Codex runs commands in a sandbox. The sandbox can block the network, a write outside the workspace, and a write into `.git/`, `.agents/`, or `.codex/` inside the workspace. So these can fail on the first try: `git commit`, `git worktree add`, `gh`, a new skill in `.agents/skills/`, and the write of `~/.agents/pstack-models.md`. A blocked command is no reason to skip its step. Run the command again with the approval request that your session describes. If the session cannot ask for approval, skip the step with the line below.

## Cursor-only features

Codex has no Cursor Automations, Bugbot, Cursor cloud agents, or built-in PR tool. When a step needs one, put one line in your reply, `Skipped in Codex: <step>. <reason>.`, then go on to the next step. Do not stop, ask, or retry. When a later step needs what the skipped step made, such as a URL or a key, leave a placeholder and name it in the line.

| Cursor | Codex |
| --- | --- |
| Cursor Automations: routines, `update_state` routine calls, `api2.cursor.sh/automations` webhooks, routine wakes, and `SendToUser` secret requests | Skip with the line. |
| Bugbot | Bugbot comments on a GitHub PR are ordinary review threads, so triage them with the forge command that the step gives. Skip a step that starts, waits for, or configures Bugbot when the PR has no Bugbot check or comment. |
| Cursor cloud agents | `environment: "cloud"` maps to a worktree, as in Subagent fields. Skip a step that needs the cloud agent itself, such as its dashboard status or its own machine. |
| A built-in PR tool | Use the forge command that the step gives, such as `gh pr create`. That is not a skip, so write no line. |
