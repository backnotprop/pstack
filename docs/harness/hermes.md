# pstack in Hermes Agent

pstack skills use Cursor names. In [Hermes Agent](https://github.com/NousResearch/hermes-agent), read this file once per session, then map each Cursor name in a skill with the tables below. `<pstack>` means the folder that holds `skills/` and `docs/`. If a Cursor field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

Install a skill from this repo with `hermes skills install backnotprop/pstack/<name>`, one name per skill. To run the whole repo from a clone instead, add its `skills/` folder to `skills.external_dirs` in `config.yaml` and Hermes loads every skill in place.

Hermes ignores `disable-model-invocation: true`, so each installed pstack skill sits in the always-injected skill index and Hermes may route to it on its own. Install the skills you want rather than all of them, turn the rest off with `hermes skills config`, and raise `skills.index_desc_limit` (default 60) if pstack's descriptions clip mid-sentence.

## Tools

| Cursor | Hermes |
| --- | --- |
| `Task` | `delegate_task`. One entry in `tasks` per worker, each with `goal`, `context`, and optional `output_schema`. `action: "steer"`, `"stop"`, and `"continue"` drive a running or finished child. |
| `AskQuestion` | `clarify`, with `questions` as a list. It is absent in `hermes chat -q`, cron, and other unattended runs, so ask in plain text or follow autonomous-run rules. |
| Open a todolist, or copy steps into the todolist tool | `todo_list`, a deferred tool: find it with `tool_search`, load its schema with `tool_describe`, then call it through `tool_call`. It is not in the startup tool list, so a step that says "open a todolist" is skipped unless you go through `tool_search`. |
| Run another pstack skill (`/name` or "the **name** skill") | `skill_view(name)` for an installed skill, or `read_file` on `<pstack>/skills/<name>/SKILL.md`. Hermes has no slash commands for skills, so when you ask the user to run one, write "use the **name** skill". |
| `Grep`, `Glob` | `search_files`, with `target: "content"` or `target: "files"`. |
| `/loop` | `cronjob_manage` (deferred, reached through `tool_search`), or `hermes cron add` in the terminal. |
| `control-ui` | `browser_exec` for a web UI, `computer_use` for the desktop. |
| Read a file, edit a file, run a command | `read_file`, `write_file`, `patch`, `terminal`. `execute_code` runs Python that calls these tools in a loop. |

## Subagent fields

| Cursor | Hermes |
| --- | --- |
| `subagent_type: generalPurpose` | Omit. `delegate_task` has one kind of child. Put the role in `goal` and `context`. |
| `poteto-agent`, `comment-sicko` | Hermes has no agent files. Paste the agent's rules into the child's `context`, and keep the kickoff line that points at `<pstack>/skills/poteto-mode/worker.md`. |
| `readonly: true` | No such field. Write "do not edit files" in the brief and check `git status` afterward. |
| `readonly: false` | Default. |
| `environment: "cloud"` | No cloud agents. Run the worker locally in its own worktree: `hermes -w`, or `git worktree add` before the call and name the path in the brief. |
| `cloud_base_branch: <b>` | Tell the worker to check out `<b>` first. |
| `run_in_background: true` | Omit. Without a consumer the children already run in the background and their results come back as a later message. |
| `resume` | Use `action: "continue"` with the child's `subagent_id`, which resumes its own conversation. |
| `file_attachments` | List the paths in the brief. `images` takes image paths a child must see. |

Four Hermes limits change what a fan-out means, so read them before `swarm`, `arena`, or `interrogate` promise N workers:

- `delegation.oneshot_max_children` caps a one-shot run (`hermes chat -q`) at 2 children by default. Asking for more fails the whole call with "Delegation budget for this one-shot run is exhausted" before any worker starts, so size the fan-out to the cap and say how many workers ran.
- `delegation.max_concurrent_children` caps parallelism at 3 by default. More tasks than that still run, in waves.
- `delegation.subagent_auto_approve` is false by default, so a dangerous command inside a child is auto-denied and the worker reports back blocked. Give workers read-only lenses, or have the user set it true for trusted batch work.
- `approvals.single_query_mode` is deny, so the same block hits the main loop of a `-q` run. A flagged command such as `python -c` fails there. Write the probe to a file and run the file.

## Models

| Cursor | Hermes |
| --- | --- |
| `claude-<family>-<version>-<effort>[-fast]`, such as `claude-opus-5-5-xhigh` | `delegate_task` has no per-call model or effort field. Children inherit the parent's model unless `delegation.provider` and `delegation.model` pin one in `config.yaml`. |
| A different model per role (`arena` runners, `interrogate` reviewers) | Needs the `advanced-delegation` plugin, which adds model routes (`delegation.backend: model_map`) and profile routes (`delegation.backend: profile_routes`). Without it, every role runs on the parent model, so say that the bakeoff or the review panel is single-model. |
| `auto` or `inherit-parent` | The default. Spawn without naming a model. |
| The `pstack-models.mdc` rule, `~/.cursor/rules/pstack-models.mdc` | `~/.agents/pstack-models.md`, the path pstack already uses for other harnesses. Hermes does not load it into the session, so read it when a skill needs a role's model. |
| A role value `<model> <effort>` | A Hermes model id, such as `claude-opus-5-5[1m]`, or `inherit-parent` when no route is configured. |

## setup-pstack

Follow its steps with these changes:

- Detect. Read `model.default` and the `delegation` block from `config.yaml` with `hermes config get`, or open the picker with `hermes model`. If `advanced-delegation` is not installed, there is one route for every role, so write `inherit-parent` on each line and say why in a comment.
- Write. Write `~/.agents/pstack-models.md`. Keep the comment lines, the `# defaults: 3` line, and one line per role. Never write role lines into `AGENTS.md`, `CLAUDE.md`, or `config.yaml`.
- Never hand-edit `config.yaml`. Use `hermes config set <key> <value>`.

## Paths

| Cursor | Hermes |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `$HERMES_HOME/skills/<category>/<name>/`, where `$HERMES_HOME` is `~/.hermes` or `~/.hermes/profiles/<name>/`. Shared folders listed in `skills.external_dirs` load too. |
| `.cursor/rules/*.mdc`, always-applied rules | `AGENTS.md`, `.hermes.md`, or `CLAUDE.md` in the project. Hermes never reads `.mdc` files. |
| Repo-local skills | `<root>/.hermes/skills/` and `<root>/.agents/skills/`, which load only after `hermes skills trust <root>`. |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `$HERMES_HOME/plugins/`, installed with `hermes plugins install`. The root `plugin.json` here is not a Hermes plugin. |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | `<pstack>/<path>` when that file exists. Read the local copy and never fetch it. Give the user the URL when they need a link. |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | `$HERMES_HOME/state.db`, a SQLite store with full-text search. Read it with the `session_search` deferred tool, or with `hermes sessions list` and `hermes sessions export <id>`. |

## Cursor-only features

Hermes has no Cursor Automations, Bugbot, Cursor cloud agents, or built-in PR tool. When a step needs one, put one line in your reply, `Skipped in Hermes: <step>. <reason>.`, then go on to the next step. Do not stop, ask, or retry. When a later step needs what the skipped step made, such as a URL or a key, leave a placeholder and name it in the line.

| Cursor | Hermes |
| --- | --- |
| Cursor Automations: routines, `update_state` routine calls, `api2.cursor.sh/automations` webhooks, routine wakes, and `SendToUser` secret requests | Skip with the line. A recurring job is `cronjob_manage`, and an event-driven run is a Hermes webhook route, but neither is a routine. |
| Bugbot | Bugbot comments on a GitHub PR are ordinary review threads, so triage them with the forge command that the step gives. Skip a step that starts, waits for, or configures Bugbot when the PR has no Bugbot check or comment. |
| Cursor cloud agents | `environment: "cloud"` maps to a local worktree, as in Subagent fields. Skip a step that needs the cloud agent itself, such as its dashboard status or its own machine. |
| A built-in PR tool | Use the forge command that the step gives, such as `gh pr create`. That is not a skip, so write no line. |
