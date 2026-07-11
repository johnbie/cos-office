#!/usr/bin/env bash
#
# notify-cos.sh — Stop hook. Sub-sessions ping the orchestrator on actionable
# signals instead of waiting out a poll interval.
#
# Wired into ~/.claude/settings.json (GLOBAL Stop hook, NOT this vault's project
# settings) because sub-sessions run under the SIBLING repos (cos-tools,
# jangwonlee, …), outside this vault — a project-scoped hook keys off the
# child's own project dir (the sibling repo) and would never fire for them, nor
# could it tell which vault spawned the child. Self-guards via COS_OFFICE_CHILD
# so it stays silent for the orchestrator and the user's own sessions, and so a
# co-resident soci-guild child (guarded by SOCI_GUILD_CHILD) never lands here.
#
# Path policy — relative by default, absolute by override (mirrors the
# `repo-path: ../<repo>` convention in Repos/<repo>/ notes): the inbox dir is
# resolved relative to the vault root carried in COS_OFFICE_VAULT, unless
# COS_OFFICE_INBOX gives an absolute dir to use verbatim. No absolute path is
# baked into this script, so it is relocatable / template-able.
#
# Flow: on each child turn-end, read the transcript tail, match an actionable
# signal, append a structured event to <inbox>/<parent>.jsonl, then best-effort
# ring a doorbell into the spawning orchestrator's tmux session. The jsonl file
# is the source of truth; the doorbell is just a nudge.
set -euo pipefail

# --- Guard: only stamped cos-office children ping. -------------------------
[[ "${COS_OFFICE_CHILD:-}" == "1" ]] || exit 0

# --- Resolve inbox dir: absolute override wins; else relative to vault. -----
if [[ -n "${COS_OFFICE_INBOX:-}" ]]; then
  INBOX_DIR="$COS_OFFICE_INBOX"
else
  VAULT="${COS_OFFICE_VAULT:-}"
  [[ -n "$VAULT" ]] || exit 0          # no anchor -> can't route, fail silent
  INBOX_DIR="$VAULT/Sessions/.inbox"
fi
STATE_DIR="$INBOX_DIR/.state"
SESSION="${COS_OFFICE_SESSION:-unknown}"

# Routing key = spawning orchestrator's tmux session name (stamped at spawn).
# Per-parent file so multiple orchestrators never race over one event; empty
# parent -> _unrouted.jsonl, no doorbell (poll backstop adopts it).
PARENT="${COS_OFFICE_PARENT:-}"
PARENT_SAFE="$(printf '%s' "${PARENT:-_unrouted}" | tr -c 'A-Za-z0-9_.-' '_')"
INBOX="$INBOX_DIR/$PARENT_SAFE.jsonl"

PAYLOAD="$(cat)"
TRANSCRIPT="$(printf '%s' "$PAYLOAD" | python3 -c 'import sys,json
try: print(json.load(sys.stdin).get("transcript_path",""))
except Exception: pass' 2>/dev/null || true)"
[[ -n "$TRANSCRIPT" && -f "$TRANSCRIPT" ]] || exit 0

# --- Extract last assistant text, match an actionable signal. --------------
# Signal vocabulary is cos-office's own: terminal / decision / transition only.
# Progress chatter is deliberately NOT pushed — the poll cadence still sees it.
PARSED="$(python3 - "$TRANSCRIPT" <<'PY' 2>/dev/null || true
import sys, json, re
path = sys.argv[1]
text = ""
try:
    with open(path) as f:
        lines = f.readlines()
    for line in reversed(lines):
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if obj.get("type") == "assistant":
            content = obj.get("message", {}).get("content", [])
            parts = [c.get("text", "") for c in content
                     if isinstance(c, dict) and c.get("type") == "text"]
            if parts:
                text = "\n".join(parts)
                break
except Exception:
    sys.exit(0)

pat = re.compile(r'\b(DONE|FAILED|BLOCKED|QUESTION|PR READY|PLAN READY)\b')
m = pat.search(text)
if not m:
    sys.exit(0)
sig = m.group(1)
line = next((l.strip() for l in text.splitlines() if sig in l), sig)
line = re.sub(r'\s+', ' ', line)[:200]
print(sig + "\t" + line)
PY
)"
[[ -n "$PARSED" ]] || exit 0

SIGNAL="${PARSED%%$'\t'*}"
SUMMARY="${PARSED#*$'\t'}"
[[ -n "$SIGNAL" ]] || exit 0

# --- Dedup: same signal+summary for this session fires once. ---------------
mkdir -p "$STATE_DIR"
SAFE="$(printf '%s' "$SESSION" | tr -c 'A-Za-z0-9_.-' '_')"
STATE_FILE="$STATE_DIR/$SAFE"
FINGERPRINT="$SIGNAL|$SUMMARY"
[[ -f "$STATE_FILE" && "$(cat "$STATE_FILE")" == "$FINGERPRINT" ]] && exit 0
printf '%s' "$FINGERPRINT" > "$STATE_FILE"

# --- Append the event. -----------------------------------------------------
TS="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
mkdir -p "$INBOX_DIR"
SESSION="$SESSION" SIGNAL="$SIGNAL" SUMMARY="$SUMMARY" TS="$TS" PARENT="$PARENT" \
  python3 -c 'import os,json; print(json.dumps({
    "ts": os.environ["TS"], "parent": os.environ["PARENT"],
    "session": os.environ["SESSION"], "signal": os.environ["SIGNAL"],
    "summary": os.environ["SUMMARY"]}))' \
  >> "$INBOX"

# --- Doorbell: wake the SPAWNING orchestrator only, if tmux-resident. -------
if [[ -n "$PARENT" ]] && tmux has-session -t "$PARENT" 2>/dev/null; then
  tmux send-keys -t "$PARENT" \
    "📨 sub-session ping ($SESSION -> $SIGNAL): drain Sessions/.inbox/$PARENT_SAFE.jsonl and act on new events"
  sleep 0.5
  tmux send-keys -t "$PARENT" Enter
fi
exit 0
