---
type: session
tags: [session, cross-vault]
created: 2026-06-14
created-at: 2026-06-14T15:50:00-07:00
status: done
host-repo: LifeguardingAcademySecondBrain
tmux-session: lgasb-upgrade
claude-conversation-id: (none — --dangerously-skip-permissions writes no JSONL)
started: 2026-06-14T15:50:00-07:00
---

# 2026-06-14 apply cos-daily-writer to LGASB

Cross-vault application: bring the now-baseline `cos-daily-writer` (skill + `daily-autowrite.sh` SessionEnd hook) into **LifeguardingAcademySecondBrain** (`/mnt/d/Dev/Work/LifeguardingAcademy/LifeguardingAcademySecondBrain`), a precursor CoS vault that is NOT a registered cos-office sibling. Vehicle: `cos-upgrade` run inside LGASB, **scoped to only the daily-writer delta** (PR #22 shipped its Phase-2 detect + Phase-4 apply). cos-tools work done (`02fcc0d`); the symlinked `cos-upgrade` is current.

## Goal

Install `cos-daily-writer` + the autowrite hook into LGASB via `cos-upgrade`, approving ONLY that delta. LGASB's structural divergences are deliberate customizations — leave them.

## Scope discipline

- **Approve ONLY** the cos-daily-writer delta. **Decline / do not touch:** guildmaster role (vs planner/coder/writer), `Codebases/` (vs `Repos/`), `Calendar/Dailies/` plural name, and any other baseline drift. Those are intentional.
- **Localize to LGASB:** daily folder `Calendar/Dailies/`; daily section shape **`What changed` / `Notes` / `Reference`** (NOT Did/Notes/Open-threads — the autowrite merge prompt must target LGASB's shape); **vault-only wiring via LGASB's existing `install_session_end_hook()`** in its bootstrap (coexist with `session-end-export.sh`, NOT into siblings); host-TZ detect; no daily template (build inline / from an existing daily).
- **Staging discipline:** commit per-delta with SPECIFIC paths. LGASB's tree has many untracked `Sessions/Exports/*.jsonl` — never `git add -A`/`.`.

## Watch-items

- Daily-shape adaptation + the different bootstrap mechanism are where a generic apply goes wrong — verify both.
- The export hook will also archive the headless writer's own transcript (minor noise); loop-guard (`COS_DAILY_AUTOWRITE`) still prevents recursion.
- LGASB's broken `configs/soci` submodule may surface in git ops — use `submodule.recurse=false`.
- LGASB is its own repo/remote; commits land on LGASB `main`. Do not push without confirming.

## Outcome

**Done — pushed (`45ac931`, `Vansoftworks/LifeguardingAcademySecondBrain` main).** `cos-upgrade` scoped to the single daily-writer delta; verified by orchestrator before push. Localizations all correct:
- `Calendar/Dailies/` (plural) — baseline `Calendar/Daily/` not copied.
- Daily section shape **`What changed` / `Notes` / `Reference`** — read `Calendar/Dailies/2026-06-13.md` to confirm; both the hook's writer prompt and the skill's smart-merge target these (not Did/Notes/Open-threads).
- Vault-only wiring — refactored LGASB's `install_session_end_hook()` to take the script path as a param; `daily-autowrite.sh` wired into the **vault's** `.claude/settings.json` only; verified the Appointments sibling has only `session-end-export.sh`, and the export wiring wasn't clobbered. Coexists with the export hook.
- TZ host-detected (`America/Los_Angeles`); loop-guard intact; no template → inline skeleton matching LGASB's shape.
- Staged 3 files by explicit path (`Skills/cos-daily-writer/SKILL.md`, `Hooks/daily-autowrite.sh`, `bootstrap.sh`); gitleaks passed; no `Sessions/Exports/*` swept.

Structural deltas left untouched (deliberate customizations): guildmaster, `Codebases/`, `Calendar/Dailies/` plural. No `.cos-manifest.yml` created (out of one-delta scope — next full `cos-upgrade` re-infers attribution). tmux session `lgasb-upgrade` killed.

**Posture note:** the hook is the first LGASB artifact that auto-pushes (its headless writer commits + pushes the daily to `main` on each vault SessionEnd) — the intended zero-touch design, surfaced to + accepted by the user. First real test fires on LGASB's next vault session-end.
