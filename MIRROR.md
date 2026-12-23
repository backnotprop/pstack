# Syncing this mirror

This repo mirrors [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) and adds its own edits: the top of `README.md`, harness-neutral rewrites in some skills, the packaging files for Claude, Codex, and Grok Build, the adapters `docs/harness/claude-cowork.md` and `docs/harness/codex.md`, and the platform pages in `docs/platforms/`.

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

   Also keep the community fixes listed under "What this mirror changes" in `README.md`, unless Cursor has shipped the same fix. Then take Cursor's version and drop the fix from that list.

   Carry only bug fixes. A PR that changes what a skill tells the agent, like a new style rule, belongs upstream at cursor/plugins. Decline it here.

3. Refresh the bundled Comment Sicko prompt, then check that no new Cursor-only instructions arrived:

   ```bash
   cp agents/comment-sicko.md skills/no-comments/references/comment-sicko.md
   git diff upstream@{1} upstream -- skills | grep -nE '\.cursor/|agent-transcripts|cursor-team-kit|create-skill|Task'
   ```

   Rewrite any new hits the same way as the existing edits. The Harness section in `skills/poteto-mode/SKILL.md` lists the mappings.

   Cursor keeps a row in `docs/harness/claude-code.md` for every Cursor name that a skill uses. When that file gains or changes a row, change the same row in `docs/harness/codex.md`.

   Then give Codex the explicit-only mark. Codex ignores `disable-model-invocation: true` and reads `agents/openai.yaml` instead, so this script writes that file for each marked skill and removes the ones it wrote for skills that lost the mark:

   ```bash
   python3 mirror-assets/codex-policy.py
   ```

4. Bring the mirror's packaging files in step with the root `plugin.json`:

   - In `.claude-plugin/plugin.json`, set `version` to the root `version` plus a mirror revision. When the root `version` changed, the revision is `+mirror.1`, such as `0.15.52+mirror.1`. When it did not change and the sync changed other files, raise the number by one. Claude installs an update only when that string changes. Copy any other field that changed in the root manifest.
   - When `description` changed, copy it to `longDescription` in `.codex-plugin/plugin.json`, and to the plugin entry in `.claude-plugin/marketplace.json` and in `.grok-plugin/marketplace.json`. Keep `shortDescription` a sentence of that description.
   - When `author` changed, copy the name to `developerName` in `.codex-plugin/plugin.json`.

   Then check those files, and both Claude manifests:

   ```bash
   python3 mirror-assets/packaging-check.py
   npx -y @anthropic-ai/claude-code plugin validate .
   ```

   Codex and Grok Build read the root `plugin.json` as the manifest, so their version needs no step.

   [`docs/platforms/packaging.md`](docs/platforms/packaging.md) lists every packaging file and which harness reads it. When a change touches one of those files or an adapter, update the page for that provider in `docs/platforms/`.

5. Add a row to the top of `SYNC-LOG.md` with the date, the upstream version, and the result. Add one also when nothing changed upstream.

6. Push both branches:

   ```bash
   git push origin main upstream
   ```

## Between syncs

A pull request that is not a sync leaves the root `version` alone. Raise the number after `+mirror.` in `.claude-plugin/plugin.json` by one, unless the pull request changes only files for maintainers: `MIRROR.md`, `SYNC-LOG.md`, `mirror-assets/`, and `docs/platforms/`. Without the new number, the change waits for Cursor's next version before it reaches a Claude install. Codex and Grok Build pick up a change without it.

`python3 mirror-assets/packaging-check.py` fails when the number should have changed.
