---
type: session
tags: [session, cos-tools, review]
created: 2026-06-13
created-at: 2026-06-13T15:30:00-07:00
status: done
repo: cos-tools
repo-code: TOOLS
tmux-session: cos-tools-rev-open (ended)
conversation-id: TBD
branch: 2026-06-13-auto-map-bootstrap-skills
pr: https://github.com/johnbie/cos-tools/pull/11
---

# 2026-06-13 cos-tools PR11 open review

A read-only review sub-session against PR #11 (auto-mapping `bootstrap.sh` + `Skills/` folder + PostToolUse rewire hook). This is the **open-ended** reviewer: told only to review the PR however it sees fit, with no seeded checklist — a deliberate counterpart to the targeted reviewer ([[2026-06-13 cos-tools PR11 targeted review]]) to surface anything the orchestrator's concern list missed.

## What

- **Scope:** review only — no edits, no branch changes, no commits/push. Reviews `git diff main...HEAD` on `2026-06-13-auto-map-bootstrap-skills`.
- **Seeding:** minimal — its own judgment on correctness, design, robustness, cross-platform, docs.
- **Output:** consolidated findings by severity with file:line + suggestion, plus an overall verdict, printed to the terminal.

## How

- Launched via `tmux new-session -d -s cos-tools-rev-open`, `claude --dangerously-skip-permissions` in `/mnt/d/cos/cos-tools`.
- Orchestrator captures the review ~10 min after launch via `tmux capture-pane`.

## Findings

Verdict: **approve-with-changes**. Caught two scoping/consent issues the targeted checklist missed — both are this reviewer's value-add.

**Should-fix (pre-merge):** (1) **bootstrap installs into _every_ git repo beside the vault, with no notion of "in-scope."** The old `__SIBLINGS__` allow-list was opt-in; the parent-scan is no-opt-out. It silently creates `.claude/agents/coder.md` inside unrelated adjacent repos (personal projects, vendored deps, cos-tools itself) — a departure from the toolkit's otherwise consent-scrupulous ethos. Fix: intersect discovery against the vault's registered code siblings (manifest `repos:` / CLAUDE.md repo table, `kind: code`), or at minimum print exactly which repos were written and skip any without a CoS repo-note. (2) **Symlinks written into siblings are absolute + machine-specific, and nothing ensures the sibling gitignores `.claude/`.** A sibling that tracks `.claude/` (common practice) could commit a broken absolute-path symlink. Fix: append `.claude/` to each written sibling's `.git/info/exclude` and/or document the hazard.

**Nits:** path matcher over-fires on nested `Agents/`/`Skills/` paths (same as targeted #3); grep fallback assumes POSIX paths (backslash-escaped Windows paths fail); `is_sibling` greps whole file; cos-add-repo wording implies the rerun targets only the new sibling when it re-wires all.

## Resolution

This reviewer's two scoping/consent findings were the highest-value of the pass and both fixed in cos-tools commit `721d706`: discovery now intersects with the vault's registered siblings (`Repos/<name>/`), and bootstrap appends `.claude/` to each written sibling's `.git/info/exclude`. Session ended.

## Reference

- [[2026-06-13 cos-tools PR11 targeted review]]
- PR #11 on `cos-tools`
