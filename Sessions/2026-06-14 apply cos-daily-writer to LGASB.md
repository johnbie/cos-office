---
type: session
tags: [session, cross-vault]
created: 2026-06-14
created-at: 2026-06-14T15:50:00-07:00
status: running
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

(pending)
