---
type: session
tags: [session]
created: 2026-06-14
created-at: 2026-06-14T02:40:00
status: draft
host-repo: cos-tools
tmux-session: cos-tools
claude-conversation-id: (tracked via tmux + branch)
started: 2026-06-14T02:42:00
---

# 2026-06-14 ship cos-ship-to-toolkit to toolkit

Record of the `coder` sub-session that ships the `cos-ship-to-toolkit` skill itself into the cos-tools baseline — the recursion / first real use of the skill. Mirrors PR #19 (which shipped `cos-skillsmith`).

## Goal

Ship `cos-ship-to-toolkit` (static-template skill, vault-only) to the cos-tools baseline. One PR off a `2026-06-14-ship-cos-ship-to-toolkit` branch from `origin/main` (`5d35cb0`):

- cos-init: `templates/Skills/cos-ship-to-toolkit/SKILL.md` (de-hardcoded), a step-3 copy bullet, a `HISTORY.md` delta row, and update the "Skills/ ships with README + cos-skillsmith" claim to include cos-ship-to-toolkit.
- cos-onboard: self-contained install alongside cos-skillsmith.
- cos-upgrade: Phase-2 detect + Phase-4 apply.
- No new authored CLAUDE.md section (mechanical orchestrator tool, not a behavioral posture).

## Bootstrap

Built from the cos-ship-to-toolkit procedure, seeded with: proven commit `cc783c3`, the static-template classification + de-hardcode list, and "mirror PR #19" as the worked template.

## Coordination back to CoS

- 

## Termination

Filled when the session ends: outcome, PR URL, branch state.
