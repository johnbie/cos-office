---
type: session
tags: [session, cos-tools, cos-init]
created: 2026-06-12
created-at: 2026-06-12T21:45:00
status: complete
repo: cos-tools
branch: 2026-06-12-cos-init-agent-wiring
conversation-id: (not captured — no JSONL written for dangerously-skip-permissions session)
started-at: 2026-06-12T21:54:49
ended-at: 2026-06-12T22:00:00
pr: https://github.com/johnbie/cos-tools/pull/10
commit: 509bef5
---

# 2026-06-12 cos-init agent wiring fix

Fix the cos-init skill to correctly wire agent files as native Claude Code subagents — creating `.claude/agents/` symlinks and a `bootstrap.sh` in scaffolded vaults — rather than framing them as tmux-only bootstrap prompts.

## What this session does

- Adds `bootstrap.sh` to `skills/cos-init/templates/` so new vaults get it on scaffold
- Updates the Scaffold section of `SKILL.md` to include the `.claude/agents/` wiring step
- Fixes `authored-prompts/agents.md` to use correct subagent framing (not "not invoked as in-process Agent calls")
- Runs `bootstrap.sh` as part of the scaffold, or documents that the user must run it before the first session

## Branch

`2026-06-12-cos-init-agent-wiring`

## Context

Discovered when scaffolding `cos-office`: the agents were unreachable to Claude Code because `.claude/agents/` was never created. Reference vault `LifeguardingAcademySecondBrain` uses `bootstrap.sh` + symlinks pattern — confirmed correct approach.

## Conversation ID

*(fill in after launch)*

## Started at

*(fill in after launch)*
