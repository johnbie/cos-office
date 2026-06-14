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

(pending)
