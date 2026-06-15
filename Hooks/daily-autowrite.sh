#!/usr/bin/env bash
# SessionEnd hook. When a Claude Code session in this vault ends, spawn a
# detached, headless `claude -p` writer that smart-merges a concise summary of
# what the session did into today's daily note (Calendar/Daily/<Pacific-date>.md)
# — so the granular work log keeps itself current with zero manual effort.
#
# LOOP-GUARD: the headless writer we spawn is itself a Claude Code session, so
# its OWN SessionEnd fires this hook again. We export COS_DAILY_AUTOWRITE=1 into
# the writer; when the hook sees that var set, it exits immediately — no
# recursion. This is the FIRST thing the script checks.
#
# The writer is launched fully DETACHED (setsid + background + all I/O
# redirected) so session exit is never delayed and a stuck writer can never
# block the user. Like rewire-claude-dir.sh, every failure is swallowed — this
# hook must never break a session's exit.
#
# Installed into .claude/settings.json by bootstrap.sh. VAULT-ONLY: bootstrap
# never threads this into a sibling repo's settings.
set -euo pipefail

# Loop-guard FIRST: the writer inherits COS_DAILY_AUTOWRITE=1; its SessionEnd
# must be a no-op or we recurse forever.
[ -n "${COS_DAILY_AUTOWRITE:-}" ] && exit 0

payload="$(cat)"

# Extract .transcript_path. Prefer jq; fall back to a tolerant grep so the hook
# works without jq installed (jq is not a CoS dependency).
tpath=""
if command -v jq >/dev/null 2>&1; then
  tpath="$(printf '%s' "$payload" | jq -r '.transcript_path // empty' 2>/dev/null || true)"
else
  tpath="$(printf '%s' "$payload" \
    | grep -oE '"transcript_path"[[:space:]]*:[[:space:]]*"[^"]*"' \
    | head -n1 \
    | sed -E 's/.*:[[:space:]]*"(.*)"$/\1/' || true)"
fi

[ -n "$tpath" ] || exit 0
[ -f "$tpath" ] || exit 0

# Sanity guard: skip trivial sessions so an empty/aborted session doesn't
# trigger a write. ~4KB of transcript is a low bar that still skips no-ops.
bytes="$(wc -c < "$tpath" 2>/dev/null || echo 0)"
[ "${bytes:-0}" -gt 4096 ] || exit 0

PROJECT="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

# Model for the headless writer. Dailies are a log-merge/summarization task, so
# Sonnet is the right tier — cheaper and faster than Opus with ample quality,
# and this fires on every session-end. Override with DAILY_MODEL if needed.
DAILY_MODEL="${DAILY_MODEL:-sonnet}"

# Day assignment uses PACIFIC time (vault convention), not UTC or local.
day="$(TZ=America/Vancouver date +%F)"
target="$PROJECT/Calendar/Daily/$day.md"
template="$PROJECT/Templates/Daily.md"

# The instruction for the headless writer. It does the smart-merge itself; the
# literal transcript path and target path are passed in so it reads/writes the
# right files.
read -r -d '' prompt <<PROMPT || true
You are the CoS daily autowriter, running headless after a Claude Code session ended in the vault at $PROJECT. Do this and nothing else, then stop:

1. Read the session transcript at: $tpath
2. Read the existing daily note at: $target . If it does not exist, create it from the template at $template, replacing the {{date}} placeholders with the date $day and the time stamped in Pacific (offset -07:00 or -08:00 per DST).
3. SMART-MERGE a TERSE summary of what the session accomplished into the daily's existing structure — under ## Did (bold-topic blocks + bullets), ## Notes, and ## Open threads as appropriate. Keep it tight, per CLAUDE.md § Communication style: short bullets, one line each wherever possible; lead with the outcome; cut filler, hedging, and narrative connective tissue; prefer a single bullet over a multi-sentence paragraph. Preserve technical substance verbatim (commit shas, paths, PR numbers, error strings) — terseness never drops those. Add ONLY what is not already captured. Never clobber, reorder, or duplicate hand-written content; if a point is already present, skip it.
4. Stage ONLY the daily note and commit it: cd $PROJECT && git add "$target" && git commit -m "daily $day: session autolog" && git push
5. If the session did nothing worth logging, make no change and do not commit.
PROMPT

# Spawn the writer DETACHED and NON-BLOCKING. setsid fully detaches it from this
# hook's process group; </dev/null and the log redirect ensure session exit is
# never delayed and nothing can hang on a permission prompt
# (--dangerously-skip-permissions). The prompt rides in via an exported env var
# (no shell-quoting hazard from a multi-line, punctuation-heavy string), and the
# loop-guard var rides along so the writer's own SessionEnd no-ops.
COS_DAILY_PROMPT="$prompt" COS_DAILY_MODEL="$DAILY_MODEL" COS_DAILY_AUTOWRITE=1 setsid bash -c \
  'claude -p "$COS_DAILY_PROMPT" --model "$COS_DAILY_MODEL" --dangerously-skip-permissions >/tmp/cos-daily-autowrite.log 2>&1' \
  </dev/null &>/dev/null &

exit 0
