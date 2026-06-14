---
type: session
tags: [session, ship-to-toolkit]
created: 2026-06-14
created-at: 2026-06-14T15:05:00-07:00
status: done
host-repo: cos-tools
tmux-session: cos-tools
claude-conversation-id: (none — --dangerously-skip-permissions writes no JSONL)
branch: 2026-06-14-ship-cos-daily-writer
started: 2026-06-14T15:05:00-07:00
---

# 2026-06-14 ship cos-daily-writer to toolkit

`cos-ship-to-toolkit` run: propagate the vault-proven `cos-daily-writer` capability into the `cos-tools` baseline so new vaults inherit it (`cos-init`), existing vaults migrate (`cos-upgrade`), and onboarded vaults get it (`cos-onboard`). One `coder` tmux sub-session, one PR off `origin/main` `550d951`. User merges.

## Goal

Ship the `cos-daily-writer` skill + the `daily-autowrite.sh` SessionEnd hook + the bootstrap SessionEnd-wiring (vault-only) to the cos-tools scaffold baseline — edited consistently across cos-init / cos-onboard / cos-upgrade + a HISTORY delta row. Proven in cos-office `main` today (commits incl. `4076930`; both on-demand and zero-touch paths tested, loop-guard + idempotency confirmed).

## Classification

- **Static template** — `Skills/cos-daily-writer/` and `Hooks/daily-autowrite.sh` ship as files under `cos-init/templates/`, de-hardcoded (no `/mnt/d/cos/cos-office`).
- **Authored** — a CLAUDE.md § Calendar cadence mention of the autowrite hook ships as spec in `authored-prompts/claude-md.md`.
- **Bootstrap change** — the template `bootstrap.sh` gains the SessionEnd-wiring step (vault-only), mirroring cos-office's.

## Key decision (user, 2026-06-14)

**Timezone:** the shipped hook must not hardcode Pacific. `cos-init` **detects the host TZ at scaffold** and writes it into the copied hook's `DAILY_TZ` (correct on UTC/WSL clocks; no 7th question). Office vault's own copy stays `America/Vancouver`.

## Posture expansion

First scaffolded artifact that spawns headless `claude -p` sessions (on SessionEnd). Flag in the PR + HISTORY Notes. Loop-guard: `COS_DAILY_AUTOWRITE` exits the hook inside the writer's own session.

## Bootstrap (prompt)

See `/tmp/cos-ship-daily-writer.txt` — instructs the coder through cos-init (template copy + step-3 bullets + TZ-detect scaffold + bootstrap wiring + authored CLAUDE.md spec + stale-claim sweep), HISTORY row, cos-onboard self-contained install, cos-upgrade Phase-2 detect + Phase-4 apply, verify, one PR.

## Outcome

**PR #22 open** — `https://github.com/johnbie/cos-tools/pull/22` (branch `2026-06-14-ship-cos-daily-writer`, 9 files +270/−21): cos-init (HISTORY + SKILL + authored-prompts/claude-md + templates/Hooks/daily-autowrite.sh + templates/Skills/cos-daily-writer/ + templates/Skills/README + templates/bootstrap.sh), cos-onboard/SKILL.md, cos-upgrade/SKILL.md. Posture expansion flagged in HISTORY. Awaiting a read-only review (session `cos-tools-review`), then user merge.

**Reviewed + fixed + MERGED.** Review (see [[2026-06-14 ship cos-daily-writer review]]) graded it a clean ship (mechanical core verified by execution), with S1 (must-fix) + S2 (should-fix). Both applied on-branch by the coder — `c84b8ef` (S2: both-absent rule unambiguous) + `24499e2` (S1: carve daily-autowrite out of attribute.md deferred-hooks). N1/N2 left as optional. **PR #22 squash-merged (`02fcc0d`, user-authorized, 2026-06-14 22:33 UTC)** — `cos-daily-writer` + the autowrite hook are now in the cos-tools baseline. Local main synced; both tmux sessions (`cos-tools`, `cos-tools-review`) killed. Manifest left at `838b2b4` (vault carries the content identically; next `cos-upgrade` restamps). Downstream follow-on (per user, separate): apply to `LifeguardingAcademySecondBrain` via the now-generalized path.
