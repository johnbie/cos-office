---
type: session
tags: [session, skillsmith, stations]
created: 2026-06-20
created-at: 2026-06-20T15:29:01-07:00
status: active
host-repo: cos-office
tmux-session: cos-skillsmith-new-station
claude-conversation-id: TBD
started: 2026-06-20T15:29:01-07:00
---

# skillsmith cos-new-station

Record of one tmux Claude sub-session launched by the orchestrator. Captures goal, bootstrap, coordination, and termination.

## Goal

Author `Skills/cos-new-station/` — a generic station scaffolder. Derived from the just-completed Lead Research station dogfood (`7b96f08`). Tool-agnostic: scaffolds `Stations/<name>/` (CLAUDE.md + mcp.json), wires folder map / manifest / gitignore, prints the `--strict-mcp-config` launch command; captures the `about:blank` bootstrap and "operator navigates, Claude reads" guardrail as browser-station patterns rather than hardcoding Chrome.

## Bootstrap

Built from `cos-skillsmith/authored-prompts/skill-author.md`, mode create, name `cos-new-station`, vault-only, sourced from the Lead Research dogfood record + `Stations/` files. Pasted as the sub-session's first message.

## Coordination back to CoS

- Worktree `../cos-office-skillsmith-new-station`, branch `2026-06-20-skillsmith-new-station`.

## Termination

Filled in when the session ends. Outcome (DONE / FAILED / partial), the skill path, restart-needed note.
