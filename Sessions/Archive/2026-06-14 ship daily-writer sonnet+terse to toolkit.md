---
type: session
tags: [session, ship-to-toolkit]
created: 2026-06-14
created-at: 2026-06-14T21:45:00-07:00
status: done
host-repo: cos-tools
repo-code: TOOLS
tmux-session: (none — coder Agent subagent, not tmux)
claude-conversation-id: (in-process subagent)
branch: 2026-06-14-daily-writer-sonnet-terse
project: (toolkit baseline)
started: 2026-06-14T21:45:00-07:00
---

# 2026-06-14 ship daily-writer sonnet+terse to toolkit

Ship two vault-proven `cos-daily-writer` refinements into the cos-tools baseline via `cos-ship-to-toolkit`. Both proven in the office vault `main`: `10be1da` (sonnet default via `DAILY_MODEL` var + `--model` flag) and `96100c3` (terse caveman-lite daily summaries — hook writer-prompt #3 + on-demand SKILL.md voice #5/shape/structure). Run as a `coder` Agent subagent (not tmux — modest single-PR change, tmux server crashed earlier tonight; precedent: PR #20 jq drop). Orchestrator launches/seeds/drives/verifies; **user merges**.

## Goal

Ship to the cos-tools baseline (cos-init template + cos-onboard + cos-upgrade + HISTORY), one PR on `2026-06-14-daily-writer-sonnet-terse` off `origin/main` `02fcc0d`:

- **Templates** (new vaults inherit): `templates/Hooks/daily-autowrite.sh` gains `DAILY_MODEL="${DAILY_MODEL:-sonnet}"` + `--model "$COS_DAILY_MODEL"` on the `claude -p` line; instruction #3 → terse form. `templates/Skills/cos-daily-writer/SKILL.md` → the three terseness edits.
- **cos-onboard** (onboarded vaults inherit): self-contained authoring text notes the sonnet default + terse summaries.
- **cos-upgrade** (existing vaults migrate): HISTORY row + Phase-2 detect + Phase-4 apply for the refinement — **customization-safe** (don't clobber a vault that tuned its own prompt/model).
- **HISTORY.md** delta row (attribution).

## Watch-items

- **De-hardcode**: keep `__DAILY_TZ__`/`$DAILY_TZ`; do NOT copy the vault's hardcoded `TZ=America/Vancouver`. `sonnet` is a fine universal default. Grep the diff for `/mnt/d/cos/cos-office` and `America/Vancouver` before PR.
- **The "both absent → install" gate stays**; the refinement is a SEPARATE customization-safe refresh, not a change to that gate.
- One PR via `gh pr create --body-file` (only remote-affecting unilateral step). Do NOT merge — user decides.

## Outcome

**PR #23 open — verified, awaiting user merge.** https://github.com/johnbie/cos-tools/pull/23 (branch `2026-06-14-daily-writer-sonnet-terse`, off `02fcc0d`, 5 files +16/−9, 5 commits one-per-skill: `ac07828` hook template, `6d5d4d9` SKILL template, `6731786` HISTORY row, `b2f5619` cos-onboard, `9bf3ed4` cos-upgrade). Ran as a `coder` Agent subagent (not tmux). Orchestrator-verified: no hardcoded vault paths/`America/Vancouver`; `__DAILY_TZ__` placeholder intact; `bash -n` clean; HISTORY row has both staleness + customization clauses; cos-upgrade has BOTH Phase-2 detect AND Phase-4 step-2d apply (customization-safe). **User merges.** After merge: vault manifest stamp unchanged (no folder-map change — content refinement only), fill Termination, archive this record.

## Termination

**Squash-merged (user-authorized 2026-06-14)** — `cos-tools` `main` now `fa4175b`; `--delete-branch` (single PR, not stacked, so safe). Local `cos-tools` `main` synced; shipped content confirmed on main (`DAILY_MODEL` in the hook template). Manifest stamp left unchanged (content refinement, no folder-map change; next `cos-upgrade` restamps). Record archived. Daily-writer sonnet + terse refinements are now in the toolkit baseline — new vaults inherit via cos-init, existing vaults migrate via cos-upgrade (customization-safe), onboarded vaults via cos-onboard.
