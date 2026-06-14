#!/usr/bin/env bash
# PostToolUse hook (matcher: Edit|Write|MultiEdit). When a file under Agents/ or Skills/
# is written or edited from a Claude Code session, re-run bootstrap.sh so the
# new or changed agent/skill is (re)wired into .claude/ — without you having to
# remember to run it by hand.
#
# Claude Code only DISCOVERS agents and skills at startup, so a session restart
# is still required to actually load a new one; this hook just keeps the links
# current and surfaces the restart reminder.
#
# Installed into .claude/settings.json by bootstrap.sh. It reads the PostToolUse
# event JSON on stdin and does nothing unless the edited path is under Agents/
# or Skills/. bootstrap.sh wires .claude/ with ln/cp (not Claude tools), so it
# never retriggers this hook — no loop.
set -euo pipefail

payload="$(cat)"

# Extract the edited file's absolute path (.tool_input.file_path). Prefer jq;
# fall back to a tolerant grep so the hook works without jq installed.
fpath=""
if command -v jq >/dev/null 2>&1; then
  fpath="$(printf '%s' "$payload" | jq -r '.tool_input.file_path // empty' 2>/dev/null || true)"
else
  fpath="$(printf '%s' "$payload" \
    | grep -oE '"file_path"[[:space:]]*:[[:space:]]*"[^"]*"' \
    | head -n1 \
    | sed -E 's/.*:[[:space:]]*"(.*)"$/\1/' || true)"
fi

[ -n "$fpath" ] || exit 0

PROJECT="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

# React only to changes under THIS vault's own Agents/ or Skills/ folders —
# anchored to the project root, so an unrelated nested path (e.g. a sibling's
# Repos/X/Agents/… mirrored in the vault, or a code file in some Skills/ dir)
# can't trigger a spurious re-wire. (A vault that renamed these folders adjusts
# the two patterns below to match its real folder names.)
case "$fpath" in
  "$PROJECT"/Agents/*|"$PROJECT"/Skills/*) ;;
  *) exit 0 ;;
esac

[ -f "$PROJECT/bootstrap.sh" ] || exit 0

# Re-wire. Swallow failures so a bad run never blocks the user's edit.
bash "$PROJECT/bootstrap.sh" >/dev/null 2>&1 || exit 0

# Surface a restart reminder. systemMessage shows a user-facing note; the edit
# has already proceeded (this is PostToolUse, exit 0).
printf '%s\n' '{"systemMessage":"Re-ran bootstrap.sh after an Agents/ or Skills/ change — restart the Claude Code session to load new or renamed agents/skills."}'
