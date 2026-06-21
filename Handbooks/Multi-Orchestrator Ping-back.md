---
type: handbook
tags: [handbook, orchestration, tmux, sub-sessions, reference]
created: 2026-06-20
created-at: 2026-06-20T16:45:00-07:00
status: active
upstream: soci-guild
---

# Multi-Orchestrator Ping-back

A reference for the **ping-back inbox** — how multiple concurrent orchestrators each get completion signals routed home from the sub-sessions they spawned, without polling and without races. It is a proven design (running in the `soci-guild` vault for SOCI work), documented here as the vault's reference page for the technique. cos-office does **not** currently run it — this is the explainer, not an installed feature. For the decision of whether to graduate it into the toolkit, see [[Sub-session Ping-back Pattern]]; for the book treatment, see the-iron-court draft "The Heralds."

## What it is

The default way an orchestrator watches its sub-sessions is **polling**: every N seconds it captures each session's tmux pane and scans for a status signal (cos-office does this — see CLAUDE.md § Driving the sub-session). That is correct and adequate for **one** orchestrator. It breaks down when several orchestrators run at once:

- **Latency** — a `BLOCKED` or `QUESTION` waits out the poll interval before anyone sees it.
- **Ownership** — every orchestrator scanning every pane is wasteful, and two orchestrators must never both act on the same child's signal (work done twice, or dropped).

Ping-back inverts the flow: the **child pushes** an actionable signal to its own orchestrator the instant it emits one, and each orchestrator handles only its own children. The poll loop demotes to a backstop for silent/stuck sessions.

## How it works

Three parts, all reusing pieces already present in a tmux-based orchestration setup.

### 1. Address — the unique session name

Each orchestrator runs in its own tmux session with a **unique name**, and that name *is* its routing address. A small launcher resolves the next free name, starts the session, and drops the orchestrator into it. In soci-guild this is the `soci-gm` shell function (`~/dotfiles/configs/soci/aliases.sh`): no arg → lowest-free `gm-N`; named arg → that name (attaches if it exists).

A child is **stamped at spawn** with the name of the orchestrator that created it — both as an environment variable the child carries and as a `parent` field in the session ledger (`sessions.json`).

> **The `$TMUX` gotcha (load-bearing).** Resolving "what session am I in" via `tmux display-message -p '#S'` only returns the right answer *from inside* a tmux session. Run outside one and it returns whatever session the server currently has focused — a wrong answer that looks valid. So the stamp must be gated on `$TMUX` being set. An orchestrator started outside tmux has no real address; its children fall through to an unrouted, poll-only path. This is why launching through the named-session alias isn't a convenience — it's what makes routing correct.

### 2. Push — the turn-end hook + doorbell

A global `Stop` hook fires on each child turn-end (in soci-guild, `Hooks/notify-guildmaster.sh`, wired in `~/.claude/settings.json` because children run under various repos, not the vault). It:

1. Guards on a per-launch env flag so it fires **only for spawned children** — never the orchestrator itself or the user's own sessions.
2. Reads the transcript tail and matches an **actionable** signal only — `DONE`, `FAILED`, `BLOCKED`, `QUESTION`, `PLAN READY`, `PLAN REVISED`. Progress chatter (`SCOUTING`, `PLANNING`, `CODING`) is deliberately ignored; it would be noise.
3. Appends one event line to `inbox/<parent>.jsonl` — shape `{ts, parent, session, signal, summary}`, deduped per session+signal+summary.
4. Rings a **doorbell**: `tmux send-keys -t <parent>` to wake that orchestrator.

### 3. Drain — per-owner inbox

Each orchestrator owns exactly one inbox file, named for its address, and reads **only** that file. It drains on three occasions: doorbell wake, boot, and the top of every health-check tick. Draining = act on each line, then move processed lines to `inbox/<name>.archive.jsonl`.

Because no two orchestrators ever touch the same file, a `BLOCKED` is handled once, by the right one. **The inbox file is the source of truth; the doorbell is only a nudge** — lose the nudge and the next poll still finds the line. Children spawned outside tmux (no parent) land in `inbox/_unrouted.jsonl`, which any orchestrator may adopt on its poll backstop.

## Why this shape

- **Degrades safely.** Strip the hook and doorbell entirely and you are back to the poll-only orchestrator: slower, but functioning. Good additions to a harness improve it when present and don't break it when absent.
- **Isolation scales.** Ownership is explicit and per-file, so adding an Nth orchestrator doesn't make the others louder or less correct.
- **Signal discipline.** Only decision/transition-worthy signals interrupt; everything else stays on the poll cadence. The interrupt budget is spent only where a human or orchestrator actually needs to act.

## When cos-office would want it

Only when single-orchestrator stops holding: running **multiple concurrent orchestrators**, or **measured, recurring poll-latency pain** on completion detection. Until then the poll loop in CLAUDE.md § Driving the sub-session is the right tool. If adopted, it ships as a toolkit feature through `cos-ship-to-toolkit` (so new/onboarded/existing vaults inherit it) — not hand-copied. The signal vocabulary, `$TMUX`-gated stamping, and per-owner drain are the transferable parts; the soci names (guildmaster, scout/scribe/mason/chisel) are not.

## Reference

- [[Sub-session Ping-back Pattern]] — the toolkit adoption-candidate framing (Repos/cos-tools/)
- [[cos-tools]] — graduation target if adopted
- soci-guild (upstream, in production): `~/soci/soci-guild/roles/guildmaster/CLAUDE.md` § "Ping-back inbox"; `soci-gm` in `~/dotfiles/configs/soci/aliases.sh`; `Hooks/notify-guildmaster.sh`
- `CLAUDE.md` § Driving the sub-session · § Launching a sub-session via tmux — cos-office's current poll-based protocol
- the-iron-court `drafts/many-princes-pingback.md` — "The Heralds," the book treatment of this pattern
