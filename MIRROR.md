# Syncing this mirror

This repo mirrors [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) and adds its own edits: the top of `README.md`, harness-neutral rewrites in some skills (including `skills/setup-pstack/SKILL.md` and `skills/poteto-mode/SKILL.md`), the dropped `model:` line in `agents/poteto-agent.md`, `extensions.com.openai` in root `plugin.json`, packaging files for Antigravity, Claude, Codex, and Grok Build, the `SessionStart` hooks (`hooks.json`, `hooks/claude-hooks.json`, `hooks/codex-hooks.json`, and `scripts/session-start.mjs`), the adapters `docs/harness/antigravity.md`, `docs/harness/claude-cowork.md`, `docs/harness/codex.md`, and `docs/harness/grok-build.md`, and the platform pages in `docs/platforms/`.

Two branches keep those edits safe:

- `upstream` holds Cursor's files exactly, with no local edits.
- `main` is `upstream` plus this mirror's edits.

Never copy Cursor's files onto `main` directly. That erases the edits.

## Steps

1. Copy Cursor's latest `pstack/` folder onto the `upstream` branch:

   ```bash
   git clone --depth 1 --filter=blob:none --sparse https://github.com/cursor/plugins.git /tmp/cursor-plugins
   git -C /tmp/cursor-plugins sparse-checkout set pstack
   git switch upstream
   rsync -a --delete --exclude .git --exclude MIRROR.md /tmp/cursor-plugins/pstack/ ./
   git add -A
   git commit -m "upstream: cursor/plugins/pstack @ $(git -C /tmp/cursor-plugins rev-parse --short HEAD)"
   ```

2. Merge it into `main`. Git applies only what changed upstream and keeps the mirror's edits:

   ```bash
   git switch main
   git merge upstream
   ```

   A conflict means Cursor changed a line this mirror also changed. Keep Cursor's new meaning and reapply the harness-neutral wording.

   Preserve these mirror edits on upstream files during merge:

   - In `plugin.json`, keep `extensions.com.openai` (Codex `interface`, `onboardingSkill`, and `"hooks": "./hooks/codex-hooks.json"`).
   - In `agents/poteto-agent.md`, keep the `model:` line omitted completely (matching `backnotprop/pstack` commit `43ce07f`), so Antigravity loads `poteto-agent` cleanly and Claude Code preserves `CLAUDE_CODE_SUBAGENT_MODEL`. Neither `agents/poteto-agent.md` nor `agents/comment-sicko.md` may carry a `model:` key.
   - In `skills/setup-pstack/SKILL.md`, keep Antigravity's `~/.gemini/config/rules/pstack-models.md` entry, Grok Build's `~/.grok/rules/pstack-models.md` entry (plain Markdown, no frontmatter, no `grok-*` replacement inside Grok Build), the plugin `../../docs/harness/<harness>.md` pointer, the two inline lines in steps 1 and 3(b) covering `<model> <effort>` and effort-less tiers, Antigravity's required `trigger: always_on` YAML frontmatter in step 5, and Antigravity and Grok Build in step 6 so both plugin and standalone `npx skills add` installs work.
   - In `skills/poteto-mode/SKILL.md`, keep Antigravity's `~/.gemini/config/rules/pstack-models.md` and Grok Build's `~/.grok/rules/pstack-models.md` (with `~/.agents/pstack-models.md` fallback) in both Subagents and Harness (`Model settings`), the Antigravity IDE transcript path (`~/.gemini/antigravity-ide`), the Grok Build transcript path (`~/.grok/sessions/<encoded-cwd>/<session-id>/`), and the `../../docs/harness/antigravity.md` and `../../docs/harness/grok-build.md` pointers. Do not add `SessionStart` hook prose to `skills/poteto-mode/SKILL.md`.
   - In `skills/swarm/SKILL.md`, `skills/arena/SKILL.md`, and `skills/interrogate/SKILL.md`, keep Antigravity's `~/.gemini/config/rules/pstack-models.md` path, Grok Build's `~/.grok/rules/pstack-models.md` path, and the `../../docs/harness/<harness>.md` pointers.
   - In `docs/harness/claude-code.md`, keep the updated `poteto-agent` `model:` row reflecting that `agents/poteto-agent.md` omits `model:`.
   - Keep the community fixes listed under "What this mirror changes" in `README.md`, unless Cursor has shipped the same fix. Then take Cursor's version and drop the fix from that list.

   Carry only bug fixes for upstream skills. A PR that changes what a skill tells the agent, like a new style rule, belongs upstream at cursor/plugins. Decline it here.

   Deliberate mirror-only exceptions:

   - `SessionStart` hooks (`scripts/session-start.mjs`, `hooks.json`, `hooks/claude-hooks.json`, and `hooks/codex-hooks.json`). They work-gate automatic poteto-mode activation on plugin installs in Antigravity, Claude Code, and Codex while keeping `/poteto-mode` as the single manual slash skill and honoring both `PSTACK_DISABLE_SESSION_HOOK=1` (or `true`) and `~/.agents/pstack-session-hook-off`. Keep these four files across syncs.
   - Progressive disclosure allowlist (`mirror-assets/skill-disclosure.py`). This mirror enables model-invocable progressive disclosure on 15 selected workflow, architecture, verification, and writing skills (leaving 45 explicit-only, including all 24 `principle-*` skills and `poteto-mode`). Re-apply with `python3 mirror-assets/skill-disclosure.py` before running `mirror-assets/codex-policy.py`.

3. Refresh the bundled Comment Sicko prompt, then check that no new Cursor-only instructions arrived:

   ```bash
   cp agents/comment-sicko.md skills/no-comments/references/comment-sicko.md
   git diff upstream@{1} upstream -- skills | grep -nE '\.cursor/|agent-transcripts|cursor-team-kit|create-skill|Task'
   ```

   Rewrite any new hits the same way as the existing edits. The Harness section in `skills/poteto-mode/SKILL.md` lists the mappings.

   Cursor keeps a row in `docs/harness/claude-code.md` for every Cursor name that a skill uses. When that file gains or changes a row, change the same row in `docs/harness/codex.md`, `docs/harness/antigravity.md`, and `docs/harness/grok-build.md`.

   Then re-apply the mirror's skill disclosure policy and give Codex the matching explicit-only marks. Codex ignores `disable-model-invocation: true` and reads `agents/openai.yaml` instead, so run `skill-disclosure.py` first, then `codex-policy.py`:

   ```bash
   python3 mirror-assets/skill-disclosure.py
   python3 mirror-assets/codex-policy.py
   ```

4. Bring the mirror's packaging files in step with the root `plugin.json`:

   - In `.claude-plugin/plugin.json`, set `version` to the root `version` plus a mirror revision. When the root `version` changed, the revision is `+mirror.1`, such as `0.15.52+mirror.1`. When it did not change and the sync changed other files, raise the number by one (for example, `0.15.51+mirror.2`). Claude installs an update only when that string changes. Copy any other shared field that changed in the root manifest, keep `"hooks": "./hooks/claude-hooks.json"`, and never copy `extensions` into `.claude-plugin/plugin.json` because `claude plugin validate --strict` rejects unknown field `extensions`.
   - In `.antigravity-plugin/plugin.json`, keep `name`, `version`, `description`, `author`, `license`, and `keywords` equal to root `plugin.json` while keeping `$schema`, `displayName`, `homepage`, `repository`, and `logo`.
   - When `description` changed, copy it to `extensions.com.openai.interface.longDescription` in root `plugin.json`, and to the plugin entry in `.claude-plugin/marketplace.json` and `.grok-plugin/marketplace.json`. Keep `extensions.com.openai.interface.shortDescription` a sentence of that description.
   - When `author` changed, copy the name to `extensions.com.openai.interface.developerName` in root `plugin.json`.
   - Never add `hooks/hooks.json` (collides across Cursor, Grok Build, Claude Code, and Antigravity), top-level `rules/` (ignored by Grok Build plugins and auto-loaded by Antigravity), top-level `bin/` (rejected by Cowork and claude.ai), or `.codex-plugin/plugin.json` (ignored by Codex once `extensions.com.openai` exists in root `plugin.json`). Keep `hooks/codex-hooks.json` free of `statusMessage` and keep `scripts/session-start.mjs` executable (`0755`).
   - Keep `model:` absent from `agents/poteto-agent.md` (and `agents/comment-sicko.md`). Upstream text in `skills/poteto-mode/SKILL.md` ("because `poteto-agent` defaults to Opus 5.5") is known harmless drift after dropping `model:`; do not re-add a `model:` line to match that sentence.

   Then run the packaging checks, hook unit tests, and CLI validators:

   ```bash
   python3 mirror-assets/skill-disclosure.py --check
   python3 mirror-assets/codex-policy.py --check
   python3 mirror-assets/packaging-check.py
   node --test mirror-assets/test-session-start.mjs
   npx -y @anthropic-ai/claude-code plugin validate --strict .
   agy plugin validate .
   agy plugin validate --strict --json .
   grok plugin validate .
   ```

   `agy plugin validate .` exits 0 with zero errors (`agents: 2`, `hooks: 1`, `skills: 60`, `agentPluginsSpec: false`) and emits only the single expected multi-tool warning that root `plugin.json` is ignored because `.antigravity-plugin/plugin.json` takes precedence. `agy plugin validate --strict --json .` exits 1 strictly on that single expected warning, with zero errors.

   Codex and Grok Build read the root `plugin.json` as the manifest, so their version updates automatically from upstream.

   [`docs/platforms/packaging.md`](docs/platforms/packaging.md) lists every packaging file and which harness reads it. When a change touches one of those files or an adapter, update the page for that provider in `docs/platforms/`.

5. Add a row to the top of `SYNC-LOG.md` with the date, the upstream version, and the result. Add one also when nothing changed upstream.

6. Push both branches:

   ```bash
   git push origin main upstream
   ```

## Between syncs

A pull request that is not a sync leaves the root `version` alone. Raise the number after `+mirror.` in `.claude-plugin/plugin.json` by one, unless the pull request changes only files for maintainers: `MIRROR.md`, `SYNC-LOG.md`, `mirror-assets/`, and `docs/platforms/`. Without the new number, the change waits for Cursor's next version before it reaches a Claude install. Antigravity, Codex, and Grok Build pick up a change without it.

`python3 mirror-assets/packaging-check.py` fails when the number should have changed.
