# Syncing this mirror

This repo mirrors [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) and adds its own edits: the top of `README.md`, harness-neutral rewrites in some skills, community fixes, and the Antigravity adapter.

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

   Then give Codex the explicit-only mark. Codex ignores `disable-model-invocation: true` and reads `agents/openai.yaml` instead, so this script writes that file for each marked skill and removes the ones it wrote for skills that lost the mark:

   ```bash
   python3 mirror-assets/codex-policy.py
   ```

4. Run the checks in [Verify](#verify). Every check must pass before the next step.

5. Add a row to the top of `SYNC-LOG.md` with the date, the upstream version, and the result. Add one also when nothing changed upstream.

6. Push both branches:

   ```bash
   git push origin main upstream
   ```

## Allowed differences

`mirror-assets/mirror-policy.json` is the machine-readable copy of this list, and `scripts/check_mirror_drift.py` fails when the two disagree. Every entry needs a reason. Add a path here and to the policy in the same commit.

`README.md` is handled separately: its top may say anything, but everything after `<!-- mirror:end -->` must match upstream byte for byte.

### Changed files

| File | Reason |
|---|---|
| `agents/comment-sicko.md` | #14: keeps comments about outside rules and marks them for review. |
| `skills/arena/SKILL.md` | Harness-neutral settings file and subagent names. |
| `skills/automate-me/SKILL.md` | Harness-neutral skill and transcript folders, and question tool names. |
| `skills/create-verification-skill/SKILL.md` | Harness-neutral skills folder. |
| `skills/how/SKILL.md` | Harness-neutral read-only subagent name. |
| `skills/interrogate/SKILL.md` | Harness-neutral general-purpose subagent name. |
| `skills/ketchup/SKILL.md` | Harness-neutral charting tool. |
| `skills/maintain-verification-skill/SKILL.md` | Harness-neutral verification-skill folder. |
| `skills/no-comments/SKILL.md` | #14: review-only path for comments about outside rules. |
| `skills/no-prose/SKILL.md` | Harness-neutral rules and skills folders. |
| `skills/poteto-help/SKILL.md` | Harness-neutral settings file and install commands. |
| `skills/poteto-mode/SKILL.md` | Harness-neutral Task, transcript, and settings wording, plus the #29 Antigravity Harness entries. |
| `skills/poteto-mode/playbooks/authoring-a-skill.md` | Harness-neutral skill folders. |
| `skills/poteto-mode/playbooks/autonomous-run.md` | Harness-neutral transcript paths. |
| `skills/poteto-mode/playbooks/eval.md` | Harness-neutral transcript wording kept at step 6 in the 2026-12-03 merge. |
| `skills/poteto-mode/playbooks/session-pickup.md` | Harness-neutral transcript paths. |
| `skills/poteto-mode/scripts/watch-pr/cli.test.ts` | #24 (cursor/plugins#1194): test for the fork and control-character fixes. |
| `skills/poteto-mode/scripts/watch-pr/github.test.ts` | #24 (cursor/plugins#1194): test for the fork and control-character fixes. |
| `skills/poteto-mode/scripts/watch-pr/github.ts` | #24 (cursor/plugins#1194): skip pull requests from forks. |
| `skills/poteto-mode/scripts/watch-pr/render.ts` | #24 (cursor/plugins#1194): strip control characters from review text. |
| `skills/poteto-mode/scripts/worktree-audit.sh` | Harness-neutral transcript paths. |
| `skills/recall/SKILL.md` | Harness-neutral transcript paths. |
| `skills/reflect/SKILL.md` | Harness-neutral transcript path. |
| `skills/setup-pstack/SKILL.md` | Harness-neutral settings file. |
| `skills/show-me-your-work/SKILL.md` | Harness-neutral transcript paths. |
| `skills/swarm/SKILL.md` | Harness-neutral settings file and subagent names. |

### Mirror-only files

| File | Reason |
|---|---|
| `MIRROR.md` | These sync instructions. |
| `SYNC-LOG.md` | Sync history. |
| `docs/harness/antigravity.md` | #29: Antigravity adapter linked from the README Install section. |
| `mirror-assets/codex-policy.py` | #26: writes the generated Codex policy files. |
| `mirror-assets/header-dark.svg` | README header image. |
| `mirror-assets/header-light.svg` | README header image. |
| `mirror-assets/mirror-policy.json` | The allowed-difference list the check reads. |
| `mirror-assets/sponsor-inbox-dark.svg` | README sponsor image. |
| `mirror-assets/sponsor-inbox-light.svg` | README sponsor image. |
| `mirror-assets/sponsor-plannotator-dark.svg` | README sponsor image. |
| `mirror-assets/sponsor-plannotator-light.svg` | README sponsor image. |
| `mirror-assets/upstream-manifest.json` | Pins the upstream revision and the hash of every upstream file. |
| `scripts/check_mirror_drift.py` | The drift check. |
| `scripts/test_mirror_drift.py` | Three-case regression test for the drift check. |
| `skills/no-comments/references/comment-sicko.md` | #14: bundled copy of `agents/comment-sicko.md`. |

### Generated files

| Pattern | Reason |
|---|---|
| `skills/*/agents/openai.yaml` | #26: written by `mirror-assets/codex-policy.py` for skills marked `disable-model-invocation`. |

## Verify

Run these from the repo root after step 3 and before the SYNC-LOG row:

```bash
python3 mirror-assets/codex-policy.py --check
python3 scripts/check_mirror_drift.py
python3 scripts/test_mirror_drift.py
```

`check_mirror_drift.py` compares the tree with `mirror-assets/upstream-manifest.json`, which pins the upstream revision and the hash of every upstream file, and allows only the differences above. Every failure names its rule (`R0`-`R7`) and the file plus line or key. It reads the working tree only and never fetches. `--upstream /tmp/cursor-plugins/pstack` adds the first differing line to `R1` and `R2` messages; `--strict` turns warnings into failures.

`test_mirror_drift.py` replays the three cases: the README tail drift fails `R1`, the fixed tree passes, and a declared difference passes.

When step 1 moves the pin, regenerate the manifest and record the revision in the same commit:

```bash
python3 scripts/check_mirror_drift.py \
  --write-manifest /tmp/cursor-plugins/pstack \
  --revision "$(git -C /tmp/cursor-plugins rev-parse HEAD)"
```
