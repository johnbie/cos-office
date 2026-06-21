---
type: reference
tags: [cos-tools, orchestration, tmux, sub-sessions]
created: 2026-06-20
created-at: 2026-06-20T16:00:00-07:00
status: active
repo-code: TOOLS
upstream: soci-guild
---

# Sub-session Ping-back Pattern

A pattern proven in the `soci-guild` vault (a separate Chief-of-Staff vault for SOCI work) that cos-tools does **not** currently implement: children push completion signals back to their orchestrator instead of being polled. This note records what the pattern is, why it exists there, and the explicit trigger for graduating it into the cos-tools toolkit. It is an adoption-candidate writeup, not a decision to adopt — cos-office's current launch protocol is poll-based and adequate for a single orchestrator.

## What the pattern is

In `soci-guild`, orchestrators ("guildmasters") are launched one-per-tmux-session via a shell function, `soci-gm` (in the user's dotfiles). The session name is unique and acts as a **routing address**. The design exists because soci-guild runs "one guildmaster in principle, 3–6 in practice" — multiple concurrent orchestrators, each owning the children it spawned.

The routing has three moving parts:

- **Stamp at spawn.** When an orchestrator spawns a child sub-session, the spawn script resolves the parent's tmux session name (`tmux display-message -p '#S'`, *only* when `$TMUX` is set) and stamps it into the child as an env var, also recording it in `sessions.json`.
- **Push on turn-end.** A global Claude Code `Stop` hook fires on each child turn-end (guarded by a per-launch env flag so only spawned children trigger it). It matches **actionable** signals — `DONE`, `FAILED`, `BLOCKED`, `QUESTION`, `PLAN READY`, `PLAN REVISED` (not progress chatter like `SCOUTING`/`CODING`) — appends an event to `inbox/<parent>.jsonl`, then rings a doorbell via `tmux send-keys -t <parent>`.
- **Drain per-owner.** Each orchestrator reads and archives only its own `inbox/<name>.jsonl`. The inbox file is the source of truth; the doorbell is just a nudge. No cross-orchestrator races. A 5-minute health-check cron is the poll backstop for silent/stuck children.

The `$TMUX` gate is load-bearing: run outside tmux, `display-message` returns the server's arbitrary current session, which would mis-route doorbells. So launching through the named-session alias is what makes routing correct; children spawned outside tmux get an empty parent and fall back to an `_unrouted.jsonl` poll-only path.

## How it relates to cos-tools today

cos-office (and the cos-tools baseline it exercises) is **single-orchestrator by design**: one orchestrator, the user is the decider, sub-sessions are `cos-<repo>` tmux sessions driven by `send-keys` / `capture-pane` polling at a 15–30s cadence (see CLAUDE.md § Driving the sub-session). There is no N-parent routing problem to solve, so most of the ping-back machinery's value — unique-name addressing, per-owner inboxes, race avoidance — has nothing to bite on here.

What *would* transfer in isolation is the **latency win**: a `Stop`-hook doorbell surfaces a `DONE`/`BLOCKED`/`QUESTION` the moment a child emits it, versus waiting out a poll interval. That is the only piece worth wanting at current scale, and it is a deliberate architectural change (a global hook + signal convention + an inbox drain step), not a copy-paste.

## How cos-tools would adopt it (trigger + path)

Adopt only when one of these is true:

- cos-office begins running **multiple concurrent orchestrators** (the condition that makes routing, not just latency, necessary), or
- poll latency on sub-session completion becomes a measured, recurring pain.

If adopted, it graduates as a **toolkit feature**, not a hand-copied vault file: author it as a cos-tools change shipped through `cos-ship-to-toolkit` (cos-init template + cos-onboard install + cos-upgrade detect/apply + a HISTORY.md delta), so new, onboarded, and existing vaults all inherit it. The signal vocabulary, the `$TMUX`-gated stamping, and the per-owner inbox drain are the parts to lift; the soci-specific names (guildmaster, scout/scribe/mason/chisel) are not.

## Reference

- [[Multi-Orchestrator Ping-back]] — handbook reference for how the mechanism works (the "wiki page")
- [[cos-tools]] — the toolkit this would graduate into
- [[cos-office]] — this vault; current poll-based launch protocol
- soci-guild — upstream vault where this pattern is in production: `~/soci/soci-guild/roles/guildmaster/CLAUDE.md` (§ "Ping-back inbox"), `soci-gm` function in `~/dotfiles/configs/soci/aliases.sh`
