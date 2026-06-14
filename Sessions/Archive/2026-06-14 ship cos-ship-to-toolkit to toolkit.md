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

**DONE** — PR #21 opened: https://github.com/johnbie/cos-tools/pull/21 (`2026-06-14-ship-cos-ship-to-toolkit`). 3 commits, 7 files (+159/−7), nothing touched `main`. Mirrors PR #19's structure exactly: cos-init (HISTORY row, SKILL.md step-3 bullet + enumeration fixes, authored claude-md.md layout row, templates/Skills/README, the new `templates/Skills/cos-ship-to-toolkit/SKILL.md`), cos-onboard self-contained install, cos-upgrade Phase-2 detect + Phase-4 step 2b apply. Orchestrator verification passed: **0 hardcoded `/mnt/d/cos/*` paths** in the shipped template, all "ships with" enumerations updated, no CLAUDE.md behavioral section (mechanical tool, correct).

**First real use of `cos-ship-to-toolkit` — dogfooded** (invoked the skill to ship itself). The skill's own procedure drove the flow.

**Coordination note:** PR #20 (`docs(cos-doctor): drop jq`, another session) is also open and edits `authored-prompts/claude-md.md` — but a **different section** (Dependencies) than #21's edit (Skills/ folder layout), so the two merge without conflict regardless of order.

**Awaiting:** user merge of PR #21 (sibling merges are the user's call). tmux `cos-tools` left running in case review revisions are needed.
