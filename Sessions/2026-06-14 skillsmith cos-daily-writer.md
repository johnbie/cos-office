---
type: session
tags: [session]
created: 2026-06-14
created-at: 2026-06-14T03:00:00
status: draft
host-repo: cos-office
tmux-session: cos-skillsmith-daily-writer
claude-conversation-id: (tracked via tmux + branch)
started: 2026-06-14T03:00:00
---

# 2026-06-14 skillsmith cos-daily-writer

Record of the `cos-skillsmith` authoring sub-session that creates `cos-daily-writer` — a zero-touch dailies writer (SessionEnd autowrite hook + on-demand skill). Third self-improving skill; built in the vault first, to be shipped to the toolkit via `cos-ship-to-toolkit` once proven.

## Goal

Author three artifacts on the worktree branch (vault-only):

1. `Skills/cos-daily-writer/SKILL.md` — on-demand `/cos-daily-writer` writing logic + documents the hook.
2. `Hooks/daily-autowrite.sh` — `SessionEnd` hook: loop-guarded (`COS_DAILY_AUTOWRITE`), no-jq stdin parse (mirror `rewire-claude-dir.sh`), detaches a headless `claude -p` that smart-merges the session into today's daily (Pacific-time day), non-blocking and non-hanging.
3. `bootstrap.sh` edit — extend the `.claude/settings.json` heredoc with a `SessionEnd` block (vault-only, conditional on the hook file present).

Smart-merge: read the existing daily, add only what isn't captured, fit the Did/Notes/Open-threads shape; never clobber/duplicate.

## Bootstrap

Built from `Skills/cos-skillsmith/authored-prompts/skill-author.md`, expanded for the hook + bootstrap edit. Q&A gate settled with the user (smart-merge, hook+skill scope, zero-touch vault-only, loop-guard, no-jq).

## Coordination back to CoS

- 

## Termination

Filled when the session ends: outcome, artifact paths, restart/enable note.
