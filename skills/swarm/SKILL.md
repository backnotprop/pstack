---
name: swarm
description: "Fan out N parallel workers, drain them, and return one report. Use for /swarm, 'swarm this', or parallel coverage, races, gauntlets, and exploration."
---

# Swarm

## Start

Open a todolist with one entry per phase before launching anything.

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape. Partition into slices, race N workers on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Pick the worker model from the `swarm workers` line in the pstack settings file (`~/.cursor/rules/pstack-models.mdc` in Cursor, `~/.claude/rules/pstack-models.md` in Claude Code, `~/.gemini/config/rules/pstack-models.md` in Antigravity with `~/.agents/pstack-models.md` fallback, `~/.grok/rules/pstack-models.md` in Grok Build with `~/.agents/pstack-models.md` fallback, and `~/.agents/pstack-models.md` in other harnesses). If the file or that line is missing, use `claude-opus-5-5-high-fast`. For `auto` or `inherit-parent`, omit `model` so the workers run on the parent model. If your subagent tool rejects a slug, use the default and say so. If it rejects the default, use the closest valid slug of the same family from its error message or your harness's model list. For a model race, name each arm's model up front. Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill.
4. Give each worker its own writable output when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Spawn all N workers in one message with `subagent_type: generalPurpose`, `environment: "cloud"`, `run_in_background: true`, and the step 3 model, left unset for `auto` or `inherit-parent`. Use `environment: "local"` only when the worker needs access to something on the user's computer.

When a worker must start from a non-default pushed branch, pass `cloud_base_branch`.

**Other harnesses.** These parameters belong to Cursor's `Task` tool, and `environment: "cloud"` runs a Cursor cloud agent. On a plugin install, read `../../docs/harness/<harness>.md` once per session for full tool and model mappings (`antigravity.md`, `claude-code.md`, `codex.md`, `grok-build.md`). In Antigravity, use `invoke_subagent` (`TypeName: "self"`), `run_workflow` for scripted fan-out, or native `swarm` for peer coordination and user-configured cross-vendor seats. In Claude Code, use `Agent` (`subagent_type: general-purpose`) or `Workflow` when available. In Codex, use `spawn_agent` (`wait_agent` or `followup_task`). In Grok Build, use `spawn_subagent` (`task`) with `isolation: "worktree"` for writers, or a workflow (Rhai `workflow` tool on the shell route, or a JS `Execute` cell with `Promise.all(host.agent(...))` on the daemon route). In OpenCode, use `task` (`subagent_type: general`). Workers run locally outside Cursor cloud, so give each writer its own worktree or output path. Keep the brief and mapped model, and drop parameters your tool does not have. If your harness has no subagent tool, as in Pi without an extension, run the workers yourself, one after another.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it.

## Phase C: Aggregate

Read the terminal results. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used.
