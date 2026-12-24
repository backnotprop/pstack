# omp adapter

How pstack maps to **oh-my-pi (`omp`)**.

## Tool and path mapping

| Cursor name in skills | omp equivalent |
| --- | --- |
| `Task` (subagent) | `task` tool (`agent: "poteto-agent"` or `"comment-sicko"`) |
| `AskQuestion` | `ask` tool |
| `TodoWrite` | `todo` tool |
| `Read` / `Edit` / `Write` / `Grep` / `Glob` / `Shell` | `read` / `edit` / `write` / `grep` / `glob` / `bash` |
| `/poteto-mode` and other skills | `/skill:poteto-mode` and `skill://<name>` |
| `~/.cursor/rules/pstack-models.mdc` | `~/.agents/pstack-models.md` (read by pstack skills; omp model roles live in `~/.omp/agent/config.yml`) |
| `agent-transcripts` | `session://` / `history://` internal URLs (`~/.omp/agent/sessions/`) |
| `cursor-team-kit` (`/deslop`, `control-ui`, `control-cli`) | Not bundled; use `unslop`, `no-comments`, `browser`, or `bash` PTY |

## Subagents

- `agents/poteto-agent.md` and `agents/comment-sicko.md` are discovered from the installed marketplace plugin.
- Both omit `model:` so they inherit the session's active model or `task.agentModelOverrides` in `~/.omp/agent/config.yml`.
- Start every subagent brief with `Read <pluginRoot>/skills/poteto-mode/worker.md before anything else.`

## Session hook opt-out

`.omp-plugin/plugin/extensions/session-start.ts` injects the work-gated `poteto-mode` notice once per session (and again after `/clear` or session switch). Disable it with `PSTACK_DISABLE_SESSION_HOOK=1` or by creating `~/.agents/pstack-session-hook-off`.
