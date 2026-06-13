---
type: session
tags: [session, cos-tools, review]
created: 2026-06-13
created-at: 2026-06-13T15:30:00-07:00
status: done
repo: cos-tools
repo-code: TOOLS
tmux-session: cos-tools-rev-targeted (ended)
conversation-id: TBD
branch: 2026-06-13-auto-map-bootstrap-skills
pr: https://github.com/johnbie/cos-tools/pull/11
---

# 2026-06-13 cos-tools PR11 targeted review

A read-only review sub-session against PR #11 (auto-mapping `bootstrap.sh` + `Skills/` folder + PostToolUse rewire hook). This is the **targeted** reviewer: seeded with a specific list of concern points and acceptance criteria the orchestrator wants checked. A sibling open-ended reviewer runs in parallel ([[2026-06-13 cos-tools PR11 open review]]).

## What

- **Scope:** review only — no edits, no branch changes, no commits/push. Reviews `git diff main...HEAD` on `2026-06-13-auto-map-bootstrap-skills`.
- **Seeded concerns:** bash correctness in `bootstrap.sh` under `set -euo pipefail`; the `cos-install:` frontmatter tag tolerance in subagent/SKILL.md loaders; `settings.json` clobber/ownership; rewire-hook loop safety, path-filter false positives, jq/grep extraction, PostToolUse output contract, matcher coverage; CRLF/exec-bit/gitattributes cross-platform; four-skill consistency + cos-upgrade migration detection; out-of-parent sibling gap.
- **Output:** consolidated findings by severity (blocker / should-fix / nit) with file:line + suggested fix, printed to the terminal.

## How

- Launched via `tmux new-session -d -s cos-tools-rev-targeted`, `claude --dangerously-skip-permissions` in `/mnt/d/cos/cos-tools`.
- Orchestrator captures the review ~10 min after launch via `tmux capture-pane`.

## Findings

Verdict: no blockers; ship after four should-fixes. Bash mostly careful, docs unusually consistent.

**Should-fix:** (1) `templates/.gitattributes` lacks `*.sh text eol=lf` — `* text=auto` can ship the scripts as CRLF on Windows checkouts, breaking bash on the WSL/cross-platform vaults this targets. (2) `bootstrap.sh:98` empty-array `for repo in "${SIBLINGS[@]}"` aborts under `set -u` on bash 3.2 (macOS default) when a vault has zero siblings — guard with `${SIBLINGS[@]+"${SIBLINGS[@]}"}`. (3) rewire hook path filter `*/Agents/*|*/Skills/*` over-matches nested paths (e.g. `Repos/X/Agents/`) — anchor to `"$CLAUDE_PROJECT_DIR"/Agents/*`. (4) `cos-install:` frontmatter-key tolerance is assumed, not verified — run a one-line empirical load test before relying on it (docs neither permit nor forbid unknown keys; evidence points to silent-ignore).

**Confirmed correct:** `.git` worktree-file detection; `install_dir` rm-before-link (no nested symlink, no source-data risk); no-loop safety (bootstrap uses ln/cp not Claude tools); heredoc literal `$CLAUDE_PROJECT_DIR`; settings.json/settings.local.json split documented consistently across all four skills; no stale old-mechanism references; HISTORY.md rows accurate.

**Nits:** `is_sibling` greps whole file not just frontmatter; grep fallback breaks on escaped-quote paths (no-jq path only); `systemMessage` fires on every matching edit (noisy); matcher could add `MultiEdit`; cos-add-repo out-of-parent "wired manually" omits the actual command.

## Resolution

All four should-fixes applied in cos-tools commit `721d706` (CRLF `*.sh eol=lf`, `set -u` empty-array guard, anchored hook path filter, and the `cos-install` frontmatter tolerance verified empirically — tolerated). Nits also addressed. Findings posted as a PR #11 comment. Session ended.

## Reference

- [[2026-06-13 cos-tools PR11 open review]]
- PR #11 on `cos-tools`
