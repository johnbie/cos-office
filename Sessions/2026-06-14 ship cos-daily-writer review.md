---
type: session
tags: [session, review]
created: 2026-06-14
created-at: 2026-06-14T15:35:00-07:00
status: running
host-repo: cos-tools
repo-code: TOOLS
tmux-session: cos-tools-review
claude-conversation-id: (none — --dangerously-skip-permissions writes no JSONL)
started: 2026-06-14T15:35:00-07:00
---

# 2026-06-14 ship cos-daily-writer review

Read-only review of PR #22 (`https://github.com/johnbie/cos-tools/pull/22`) — the `cos-ship-to-toolkit` run that ships `cos-daily-writer` (skill + SessionEnd autowrite hook + bootstrap wiring) into the cos-tools scaffold baseline. Runs against the same `cos-tools` working tree as the still-live `cos-tools` coder session; read-only, so concurrent access is safe.

## Goal

Audit PR #22 against the `cos-ship-to-toolkit` checklist and for general correctness: de-hardcoding (no vault paths), TZ parameterization (detect-at-scaffold), vault-only wiring (not siblings), three-skill coupling completeness (cos-upgrade BOTH detect+apply, cos-onboard self-contained, HISTORY format + both rules + posture flag), stale-claim fixes, and whether the shipped hook/skill would actually work in a fresh scaffold / upgrade / onboard. Then decide what (if anything) is worth applying before merge.

## Outcome

**Clean ship, verified by execution.** De-hardcoding clean (0 vault-specifics in templates), TZ parameterization works (`__DAILY_TZ__` → `timedatectl||/etc/timezone||UTC`, `|`-delimited sed; tested live), vault-only bootstrap wiring correct + idempotent, loop-guard byte-identical, settings.json valid with/without the daily block, both scripts pass `bash -n`, stale single-hook claims fixed across all three SKILL.md + claude-md.md.

Findings (PR #22):
- **S1 (must-fix)** — `cos-upgrade/authored-prompts/attribute.md:66` still claims SessionEnd-hook "absence is never a delta"; this PR makes the daily-autowrite hook that delta, and `cos-upgrade/SKILL.md:45` references that file → contradictory executor guidance. Amend line 66 to carve out the daily hook (+ ideally add a 6th check to the § Bootstrap script "five things").
- **S2 (should-fix)** — cos-upgrade detect wording conflates "stale if not *both* present" with the per-half customization carve-out. Apply gate ("both absent") is correct; tighten phrasing so a one-present/one-removed partial state isn't proposed for re-add.
- **N2 (notable)** — autowrite prompt's unconditional `git push` errors on remote-less fresh cos-init vaults (harmless: detached, commit lands locally, error → log). Optional: guard push on upstream configured.
- **N1 (minor)** — cos-onboard `claude-md.md` § Calendar cadence omits the autowrite (relies on SKILL.md inline note). Optional.

**Decision (to action when user returns):** apply S1 (+S2) on the PR branch before merge; N1/N2 optional. User stopped the listening loop 2026-06-14 ~15:00 PDT; will prompt manually. tmux sessions `cos-tools` (coder, idle) + `cos-tools-review` (idle) left alive for the follow-up. PR #22 open, unmerged.
