#!/usr/bin/env bash
# Install vault-shared Agents and Skills into the local .claude/ directories of
# the vault and its sibling repos. Symlinks where possible; falls back to copy
# on filesystems that don't support symlinks (some Windows + WSL setups).
#
# What goes where is AUTO-MAPPED — there are no hardcoded repo, agent, or skill
# lists to maintain:
#   * Every Agents/*.md and every Skills/<name>/ is installed into the vault's
#     own .claude/, so the orchestrator session discovers them.
#   * Any agent or skill whose frontmatter carries `cos-install: sibling` is
#     ALSO installed into every REGISTERED sibling repo (a git repo beside the
#     vault that the vault has a Repos/<name>/ note for), so it is discoverable
#     from a session launched inside that repo. Unregistered adjacent repos are
#     left untouched.
# Adding a new agent/skill (just tag it) or registering a new sibling (via
# cos-add-repo, which creates its Repos/<name>/ note) therefore needs no edit to
# this script.
#
# .claude/ is gitignored (per-machine), so these links are not committed — this
# script regenerates them. Safe and idempotent: re-run after pulling vault
# updates, registering a sibling, or cloning fresh, then restart any open
# Claude Code session.

set -euo pipefail
shopt -s nullglob

VAULT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PARENT="$(dirname "$VAULT")"
VAULT_NAME="$(basename "$VAULT")"

# Symlink a single file (an agent .md), copying as a fallback.
install_file() {
  local src="$1" dst="$2"
  mkdir -p "$(dirname "$dst")"
  if ln -sfn "$src" "$dst" 2>/dev/null; then
    echo "  link  $dst"
  else
    cp -f "$src" "$dst"
    echo "  copy  $dst (symlink unsupported)"
  fi
}

# Symlink a whole directory (a skill folder), copying as a fallback. Remove any
# existing target first so a real directory doesn't end up with a nested link.
install_dir() {
  local src="$1" dst="$2"
  mkdir -p "$(dirname "$dst")"
  if [ -e "$dst" ] || [ -L "$dst" ]; then rm -rf "$dst"; fi
  if ln -sfn "$src" "$dst" 2>/dev/null; then
    echo "  link  $dst/"
  else
    cp -rf "$src" "$dst"
    echo "  copy  $dst/ (symlink unsupported)"
  fi
}

# An agent file / skill is sibling-bound when its YAML frontmatter declares it.
# Scoped to the leading ---…--- block so a `cos-install: sibling` line in the
# document body (e.g. prose documenting the convention) can't false-positive.
is_sibling() {
  # NB: a bare `exit` in a main rule still runs END, so we set a flag and let
  # END decide the status rather than `exit 0`/`exit 1` from the main rules.
  awk '
    NR==1 && $0 !~ /^---[[:space:]]*$/ { exit }                                  # no frontmatter
    NR==1 { infm=1; next }
    infm && /^---[[:space:]]*$/ { exit }                                         # end of frontmatter
    infm && tolower($0) ~ /^cos-install:[[:space:]]*sibling[[:space:]]*$/ { found=1; exit }
    END { exit (found ? 0 : 1) }
  ' "$1" 2>/dev/null
}

# Per-machine: make sure a sibling repo ignores the .claude/ we drop into it, so
# the absolute, machine-specific symlinks can never be committed and break on
# another clone. .git/info/exclude is local and uncommitted — the right place.
exclude_claude_in_repo() {
  local repo="$1" exclude="$1/.git/info/exclude"
  [ -d "$repo/.git" ] || return 0          # worktree (.git file) — skip; rare for siblings
  mkdir -p "$repo/.git/info"
  grep -qxF '.claude/' "$exclude" 2>/dev/null || printf '.claude/\n' >> "$exclude"
}

# Discover in-scope sibling repos: a git repo directly beside the vault that the
# vault has REGISTERED (i.e. has a Repos/<name>/ note folder for). Registration
# is the opt-in — bootstrap never writes into an adjacent repo the vault doesn't
# track. (Out-of-parent siblings aren't found here; cos-add-repo flags those.)
SIBLINGS=()
SKIPPED=()
for d in "$PARENT"/*/; do
  d="${d%/}"
  name="$(basename "$d")"
  [ "$name" = "$VAULT_NAME" ] && continue
  [ -e "$d/.git" ] || continue
  if [ -d "$VAULT/Repos/$name" ]; then
    SIBLINGS+=("$d")
  else
    SKIPPED+=("$name")
  fi
done

echo "Vault:    $VAULT"
if [ "${#SIBLINGS[@]}" -gt 0 ]; then
  echo "Siblings: ${SIBLINGS[*]##*/}  (registered in Repos/)"
else
  echo "Siblings: (no registered siblings found beside the vault)"
fi
if [ "${#SKIPPED[@]}" -gt 0 ]; then
  echo "Skipped:  ${SKIPPED[*]}  (adjacent git repos not registered in Repos/ — left untouched)"
fi
echo

echo "Installing agents into vault .claude/agents/"
for agent in "$VAULT/Agents"/*.md; do
  base="$(basename "$agent")"
  [ "$base" = "README.md" ] && continue
  install_file "$agent" "$VAULT/.claude/agents/$base"
done

echo
echo "Installing skills into vault .claude/skills/"
for skill in "$VAULT/Skills"/*/; do
  skill="${skill%/}"
  [ -f "$skill/SKILL.md" ] || continue
  install_dir "$skill" "$VAULT/.claude/skills/$(basename "$skill")"
done

echo
echo "Installing sibling-tagged agents/skills into registered sibling repos"
if [ "${#SIBLINGS[@]}" -eq 0 ]; then
  echo "  (no registered siblings — nothing to do)"
fi
# ${arr[@]+"${arr[@]}"} expands safely under `set -u` when the array is empty
# (matters on bash 3.2, e.g. macOS's default shell).
for repo in ${SIBLINGS[@]+"${SIBLINGS[@]}"}; do
  exclude_claude_in_repo "$repo"
  for agent in "$VAULT/Agents"/*.md; do
    base="$(basename "$agent")"
    [ "$base" = "README.md" ] && continue
    is_sibling "$agent" || continue
    install_file "$agent" "$repo/.claude/agents/$base"
  done
  for skill in "$VAULT/Skills"/*/; do
    skill="${skill%/}"
    [ -f "$skill/SKILL.md" ] || continue
    is_sibling "$skill/SKILL.md" || continue
    install_dir "$skill" "$repo/.claude/skills/$(basename "$skill")"
  done
done

# Wire the PostToolUse "rewire" hook into the per-machine .claude/settings.json,
# so editing or adding an Agents/ or Skills/ file re-runs this script
# automatically. bootstrap owns this file and rewrites it each run; put your own
# settings (extra hooks, permissions) in .claude/settings.local.json — Claude
# Code merges both, and bootstrap never touches the .local one. Skipped if the
# hook script isn't present.
echo
if [ -f "$VAULT/Hooks/rewire-claude-dir.sh" ]; then
  mkdir -p "$VAULT/.claude"

  # The SessionEnd daily-autowrite block is included only when its hook script
  # is present. Both hooks are VAULT-ONLY — they are wired into the vault's own
  # .claude/settings.json here and never threaded into a sibling repo's settings.
  session_end_block=""
  if [ -f "$VAULT/Hooks/daily-autowrite.sh" ]; then
    session_end_block=',
    "SessionEnd": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "bash \"$CLAUDE_PROJECT_DIR/Hooks/daily-autowrite.sh\""
          }
        ]
      }
    ]'
  fi

  cat > "$VAULT/.claude/settings.json" <<JSON
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write|MultiEdit",
        "hooks": [
          {
            "type": "command",
            "command": "bash \"\$CLAUDE_PROJECT_DIR/Hooks/rewire-claude-dir.sh\""
          }
        ]
      }
    ]$session_end_block
  }
}
JSON
  echo "Wired PostToolUse rewire hook into .claude/settings.json"
  if [ -f "$VAULT/Hooks/daily-autowrite.sh" ]; then
    echo "Wired SessionEnd daily-autowrite hook into .claude/settings.json"
  else
    echo "Skipped SessionEnd daily-autowrite hook (Hooks/daily-autowrite.sh not present)"
  fi
else
  echo "Skipped rewire hook (Hooks/rewire-claude-dir.sh not present)"
fi

echo
echo "Done. Restart any open Claude Code session to pick up changes."
