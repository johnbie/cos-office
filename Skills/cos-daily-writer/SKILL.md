---
name: cos-daily-writer
description: Write or update today's daily note from session context, and draft cadence rollups. Invoke from the orchestrator session in a CoS vault when the user or orchestrator wants today's daily (Calendar/Daily/<date>.md) written or updated from what a session just did, when asked to "log this to the daily" / "update today's note", or when drafting a weekly/monthly/quarterly review from the cycle's dailies. Pairs with a zero-touch SessionEnd hook (Hooks/daily-autowrite.sh) that auto-merges a session summary into today's daily when any vault session ends — this skill is the on-demand path and the documentation for that automation.
---

# cos-daily-writer

The daily note is the atom of the calendar cadence — the granular log every weekly, monthly, and quarterly rollup summarizes. Keeping it current by hand is exactly the kind of recurring chore that decays: a session does real work, the work lands in git, but the daily never catches the narrative. This skill keeps the daily current two ways: an **on-demand path** (the orchestrator merges a session's work into today's note when asked) and a **zero-touch path** (a SessionEnd hook spawns a headless writer that does the same automatically when any vault session ends). Both produce the same shape and both commit direct to `main`.

This skill is **vault-only** — it runs in the orchestrator session against the vault, and it is never installed into a sibling repo.

## On-demand: write or update today's daily

When the user or orchestrator wants today's work captured:

1. **Resolve today in Pacific time.** Day assignment uses Pacific, not UTC or machine-local: `day="$(TZ=America/Vancouver date +%F)"`. The target is `Calendar/Daily/$day.md`.
2. **Read the existing daily.** If `Calendar/Daily/$day.md` exists, read it — you are merging into it, not replacing it. If it does not exist, create it from `Templates/Daily.md`, replacing the `{{date}}`/`{{time}}` placeholders with the Pacific date and a `created-at` timestamp carrying the Pacific offset (`-07:00` in PDT, `-08:00` in PST).
3. **Gather the session context** — the transcript span, session record, or whatever the work to log is. Don't author blind; summarize what actually happened.
4. **Smart-merge** the summary into the daily's existing structure (see the shape below). Add **only what is not already captured** — never clobber, reorder, or duplicate hand-written content. If a point is already present, skip it. Decisions and surfaced judgment calls go under `## Notes`; unfinished work and follow-ups go under `## Open threads`.
5. **Match voice — keep it terse.** Follow CLAUDE.md § Communication style: direct, short bullets (one line each wherever possible), no filler/hedging/narrative prose; lead with the outcome. Prefer a single bullet over a multi-sentence paragraph. Technical substance (commits, paths, PR numbers, error strings) stays verbatim — terseness never drops those.
6. **Commit direct to `main` and push** — per dev-flow, the vault takes daily updates straight to `main`, no PR:

   ```sh
   cd /mnt/d/cos/cos-office \
     && git add "Calendar/Daily/$day.md" \
     && git commit -m "daily $day: <short note>" \
     && git push
   ```

   Stage only the daily note — never `git add -A`.

## The daily shape

The note the smart-merge must fit (and the hook must produce):

```markdown
---
type: daily
tags: [daily]
created: YYYY-MM-DD
created-at: YYYY-MM-DDTHH:mm:ss-07:00
---

# YYYY-MM-DD

## Plan
- forward-looking intentions for the day

## Did
**Bold topic block.**
- terse bullets of what happened, one line each where possible, with commits/PRs/paths verbatim

## Notes
- decisions, surfaced judgment calls, context worth keeping

## Open threads
- unfinished work, follow-ups, carried items
```

`## Did` is organized as bold topic blocks (one per workstream) followed by bullets. Keep bullets tight — a bold block groups several one-line bullets, not multi-sentence paragraphs. The merge appends a new block or extends an existing one — it does not flatten the structure.

## Cadence rollups

When the user wants a weekly / monthly / quarterly review (per CLAUDE.md § Calendar cadence), this skill drafts it from the cycle's dailies:

- **Weekly** (`Calendar/Weekly/YYYY-Www.md`) — two or three sentences summarizing the week's dailies; the dailies hold the detail.
- **Monthly** (`Calendar/Monthly/YYYY-MM.md`) — an "is the plan still valid?" check against the quarterly direction, drawn from the month's dailies/weeklies.
- **Quarterly** (`Calendar/Quarterly/YYYY-Qn.md`) — review and reset direction.

Offer to auto-draft from the cycle's notes; the user accepts the draft or writes fresh. Commit direct to `main`.

## Zero-touch: the SessionEnd autowrite hook

`Hooks/daily-autowrite.sh` runs on **every** Claude Code SessionEnd in the vault. It does the on-demand flow above automatically, so the daily stays current with no one asking. How it works:

- **Trigger.** Claude Code fires the `SessionEnd` hook (registered in `.claude/settings.json`) when a vault session ends. The hook reads the event payload on stdin.
- **Loop-guard, first thing.** The hook spawns a headless `claude -p` writer — itself a Claude Code session whose own SessionEnd would re-fire the hook. The writer inherits `COS_DAILY_AUTOWRITE=1`; the hook checks `[ -n "${COS_DAILY_AUTOWRITE:-}" ] && exit 0` at the top, so the writer's exit is a no-op. No recursion.
- **No hard jq dependency.** It extracts `transcript_path` with the jq-or-grep-fallback pattern (mirroring `rewire-claude-dir.sh`) — jq is used if present, a tolerant `grep`/`sed` otherwise. jq is not a CoS dependency.
- **Pacific date.** The target day is `TZ=America/Vancouver date +%F`, matching the vault's daily day-assignment convention.
- **Detached, non-blocking.** The writer is launched with `setsid … &`, stdin from `/dev/null`, all output to `/tmp/cos-daily-autowrite.log`. Session exit is never delayed, and a stuck writer can never block the user. It runs `--dangerously-skip-permissions` so it never stalls at a permission prompt.
- **Sanity guard.** It only spawns if the transcript file exists and is non-trivial (> ~4 KB), so a trivial or aborted session doesn't trigger a write.
- **Smart-merge + commit.** The headless writer reads the transcript and today's daily, merges only what's new into the Did/Notes/Open-threads shape, then `git add`s the daily, commits (`daily <day>: session autolog`), and pushes.

### Enabling / disabling it

The hook is **wired by `bootstrap.sh`**, which writes the `SessionEnd` block into `.claude/settings.json` only when `Hooks/daily-autowrite.sh` is present. It is **vault-only** — bootstrap never threads it into a sibling repo's settings.

- **Enable:** ensure `Hooks/daily-autowrite.sh` exists, run `./bootstrap.sh`, restart the session.
- **Disable:** remove (or rename) `Hooks/daily-autowrite.sh` and re-run `./bootstrap.sh` — the `SessionEnd` block is then omitted. `.claude/settings.json` is gitignored and bootstrap-owned; don't hand-edit it (put per-machine settings in `.claude/settings.local.json`, which bootstrap never touches).

## Failure modes

- **Hook blocks or delays session exit** → it can't: the writer is fully detached (`setsid`, backgrounded, I/O redirected). The hook itself does no heavy work and always `exit 0`s.
- **Duplicate entries in the daily** → the merge is additive-only and dedups against existing content; it adds a point only if not already present, and never reorders or clobbers hand-written prose. If duplicates still appear, the source was ambiguous — prefer the hand-written version and tighten the merge.
- **Wrong day's note** → day assignment is always Pacific (`TZ=America/Vancouver`), never UTC or machine-local. A note landing on the wrong date means the TZ wasn't applied — check the `day=` line.
- **Recursion / runaway writers** → the `COS_DAILY_AUTOWRITE` loop-guard exits the hook immediately inside the writer's own session. If a writer ever hangs, it's detached and harmless; inspect `/tmp/cos-daily-autowrite.log`.
- **jq absent** → expected; the grep/sed fallback extracts `transcript_path` without it.

## Reference

- `Hooks/daily-autowrite.sh` — the SessionEnd hook this skill documents and pairs with
- `Templates/Daily.md` — the template a missing daily is created from
- [[2026-06-14]] — an exemplar daily showing the Did/Notes/Open-threads shape
- `CLAUDE.md` § Calendar cadence · § Documentation conventions · § Communication style · § Working with shell tools in this vault · § Development flow
- `bootstrap.sh` — wires the hook into `.claude/settings.json` (vault-only) when the hook file is present
