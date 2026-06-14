---
type: session
tags: [session]
created: 2026-06-14
created-at: 2026-06-14T01:45:00
status: draft
host-repo: cos-tools
tmux-session: cos-tools
claude-conversation-id: (pending — JSONL not yet flushed)
started: 2026-06-14T01:47:00
---

# 2026-06-14 ship cos-skillsmith in cos-tools

Record of the tmux coder sub-session that ships the `cos-skillsmith` skill through the toolkit — so `cos-init` lays it down in new vaults, `cos-onboard` adds it to onboarded ones, and `cos-upgrade` brings existing vaults current.

## Goal

Make `cos-skillsmith` a toolkit-shipped skill. On a `2026-06-14-ship-cos-skillsmith` branch in `cos-tools`, started from `origin/main`, open one PR that:

- Adds `skills/cos-init/templates/Skills/cos-skillsmith/` (SKILL.md + `authored-prompts/skill-author.md`), de-hardcoded to `<vault>`-relative placeholders (the vault copy hardcodes `/mnt/d/cos/cos-office`).
- Updates `cos-init`'s step 3 to `cp -r` the new skill template into `<vault>/Skills/`, and corrects the "Skills/ ships with only its README.md" language.
- Adds a `cos-init/HISTORY.md` delta row for the new shipped skill (this drives `cos-upgrade` staleness detection).
- Adds the "Self-improving skills" section to `cos-init`'s authored `claude-md.md` so new vaults document the capability.
- Updates `cos-onboard` to install `cos-skillsmith` self-contained alongside the Skills README.
- Updates `cos-upgrade` so existing vaults pick the skill up (HISTORY-driven; add an explicit line if needed).

## Bootstrap

The exact prompt the orchestrator pastes (see § Coordination). Points the coder at the canonical vault copy at `/mnt/d/cos/cos-office/Skills/cos-skillsmith/` to adapt from.

## Coordination back to CoS

- 

## Termination

Filled when the session ends: outcome (DONE / FAILED / partial), PR URL, branch state.
