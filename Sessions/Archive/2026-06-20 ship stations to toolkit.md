---
type: session
tags: [session, ship-to-toolkit, stations]
created: 2026-06-20
created-at: 2026-06-20T16:20:26-07:00
status: done
host-repo: cos-tools
tmux-session: cos-tools
claude-conversation-id: 3fbd49f0-fe6f-4039-88a5-44ac90a76b1b
started: 2026-06-20T16:20:26-07:00
---

# ship stations to toolkit

Record of one tmux `coder` sub-session launched by the orchestrator. Captures goal, bootstrap, coordination, and termination.

## Goal

Ship the `Stations/` convention + `cos-new-station` skill into the cos-tools baseline so all three scaffold skills carry it: cos-init (static `Stations/` template + `cos-new-station` skill template + scaffold-copy bullets + authored CLAUDE.md § Stations + folder-map row), cos-init/HISTORY.md delta row, cos-onboard (self-contained Stations install in Phase 5), cos-upgrade (Phase-2 detect + Phase-4 apply). One PR from `origin/main`. De-hardcode `/mnt/d/cos/cos-office` in all shipped material.

Proven in office vault `main`: Stations convention (`428d453`), Lead Research dogfood verified (`7b96f08`), `cos-new-station` skill created (`9f84160`) and tuned with action-station guardrail guidance (`5ab5413`).

## Bootstrap

Built and pasted as the sub-session's first message (see Step 2). Points the coder at the vault source files: `Stations/README.md`, `Stations/Lead Research/{CLAUDE.md,mcp.json}`, `Skills/cos-new-station/SKILL.md`.

## Coordination back to CoS

- Branch `2026-06-20-stations` off `cos-tools` `origin/main`. Never commit to `cos-tools` main; only `gh pr create` is unilateral.
- PR #24 open: https://github.com/johnbie/cos-tools/pull/24 — 4 commits (cos-init template+steps, HISTORY row, cos-onboard self-contained, cos-upgrade detect+apply). Orchestrator verify passed: 0 hardcoded vault paths; HISTORY row states both staleness + customization; cos-upgrade has Phase-2 detect + Phase-4 apply; cos-onboard self-contained; manifest + gitignore + action-station tune all present.
- Awaiting user merge (sibling merge is the user's call). After merge: update office manifest stamp if warranted, then archive this record.

## Termination

DONE. PR #24 (https://github.com/johnbie/cos-tools/pull/24) — 4 commits across cos-init / HISTORY / cos-onboard / cos-upgrade — verified by the orchestrator and **merged by the user** into `cos-tools` `main` (merge `c1a2e00`). Branch `2026-06-20-stations` deleted. Office manifest stamp bumped: `baseline-commit` → `c1a2e00`, `last-upgraded` → 2026-06-20 (the Stations convention moved the baseline). The Stations capability now ships to new vaults (cos-init), migrates to existing ones (cos-upgrade), and reaches onboarded ones (cos-onboard).
