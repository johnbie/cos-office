#!/usr/bin/env bash
# Install vault-shared Agents into the local .claude/agents/ directories of
# the vault and its sibling repos. Symlinks where possible; falls back to copy
# on filesystems that don't support symlinks (some Windows + WSL setups).
#
# .claude/ is gitignored (per-machine), so these links are not committed — this
# script regenerates them. Safe and idempotent: re-run after pulling vault
# updates or cloning fresh, then restart any open Claude Code session.

set -euo pipefail

VAULT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PARENT="$(dirname "$VAULT")"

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

echo "Vault: $VAULT"
echo

echo "Installing agents into vault .claude/agents/"
for agent in "$VAULT/Agents"/*.md; do
  [ "$(basename "$agent")" = "README.md" ] && continue
  install_file "$agent" "$VAULT/.claude/agents/$(basename "$agent")"
done

echo
echo "Installing code-executor (coder) into sibling code repos"
# The code-executor runs bound to one sibling repo. Install it into each
# sibling's .claude/agents/ so it is discoverable from a session launched
# inside that repo. Add sibling repo names here as they are registered.
for name in cos-tools; do
  repo="$PARENT/$name"
  if [ -d "$repo" ]; then
    install_file "$VAULT/Agents/coder.md" "$repo/.claude/agents/coder.md"
  else
    echo "  skip  $repo (not present)"
  fi
done

echo
echo "Done. Restart any open Claude Code session to pick up changes."
