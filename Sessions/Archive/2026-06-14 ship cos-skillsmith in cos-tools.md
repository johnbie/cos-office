---
type: session
tags: [session]
created: 2026-06-14
created-at: 2026-06-14T01:45:00
status: done
host-repo: cos-tools
tmux-session: cos-tools
claude-conversation-id: (JSONL not located in projects dir on this setup; tracked via PR #19)
started: 2026-06-14T01:47:00
ended: 2026-06-14T01:58:00
pr: https://github.com/johnbie/cos-tools/pull/19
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

**DONE** — PR #19 opened: https://github.com/johnbie/cos-tools/pull/19 (`2026-06-14-ship-cos-skillsmith`). Three logical commits, nothing touched `main`. Files (8): cos-init `HISTORY.md`, `SKILL.md`, `authored-prompts/claude-md.md`, `templates/Skills/README.md`, the new `templates/Skills/cos-skillsmith/{SKILL.md, authored-prompts/skill-author.md}`; cos-onboard `SKILL.md`; cos-upgrade `SKILL.md`. Coder reported all verifications passed (valid frontmatter, no hardcoded `/mnt/d/cos/cos-office` paths in templates, "ships with only its README" claims updated, HISTORY format matched). cos-upgrade given explicit detect+install logic (HISTORY row drives attribution, but its apply step is per-delta explicit).

**Awaiting:** user review + merge of PR #19 (sibling merges are the user's call). tmux session `cos-tools` left running for now.
