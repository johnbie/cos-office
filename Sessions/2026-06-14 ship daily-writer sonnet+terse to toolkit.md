---
type: session
tags: [session, ship-to-toolkit]
created: 2026-06-14
created-at: 2026-06-14T21:45:00-07:00
status: running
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

_(pending)_
