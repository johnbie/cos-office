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
ended-at: 2026-06-13T06:33:31
pr: https://github.com/johnbie/cos-tools/pull/10
pr-state: merged (squash 67f40fc)
commits: 509bef5 eda57cd 0611f95 fb9ae5c
---

# 2026-06-12 cos-init agent wiring fix

Fix the cos-init skill to correctly wire agent files as native Claude Code subagents — creating `.claude/agents/` symlinks and a `bootstrap.sh` in scaffolded vaults — rather than framing them as tmux-only bootstrap prompts.

## What this session does

Propagates the agent-wiring correctness fix across all four skills, on one branch / one PR (#10).

**cos-init** (commit 509bef5, done):
- Adds `bootstrap.sh` to `skills/cos-init/templates/` (uses `__SIBLINGS__` / `__CODE_EXECUTOR__` placeholders filled at scaffold)
- Updates `SKILL.md` Scaffold to wire `.claude/agents/`
- Fixes `authored-prompts/agents.md` subagent framing

**cos-onboard** (in progress):
- Fix wrong "tmux bootstrap prompts / not in-process" framing in `authored-prompts/agents.md`
- Add bootstrap.sh authoring + `.claude/agents/` wiring to apply phase, gated behind plan-phase approval (interpretive: detect → propose → confirm)

**cos-add-repo** (in progress):
- Finalize step: append new sibling to bootstrap.sh list + re-run, gated on `kind: code`; handle missing-bootstrap.sh gracefully

**cos-upgrade** (in progress):
- Add bootstrap.sh + agent-wiring to Phase 2 diff and Phase 4 apply so precursor vaults get offered the fix; no manifest schema change

## Branch

`2026-06-12-cos-init-agent-wiring`

## Context

Discovered when scaffolding `cos-office`: the agents were unreachable to Claude Code because `.claude/agents/` was never created. Reference vault `LifeguardingAcademySecondBrain` uses `bootstrap.sh` + symlinks pattern — confirmed correct approach.

## Conversation ID

*(fill in after launch)*

## Started at

*(fill in after launch)*
