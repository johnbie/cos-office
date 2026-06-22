---
type: session
tags: [session, review, diagrams, cos-tools]
created: 2026-06-21
created-at: 2026-06-21T21:05:00-07:00
status: running
repo: TOOLS
host-repo: cos-tools
tmux: cos-review
conversation-id: 01076f91-fecf-47e2-a6bb-28cdb3b0d667
---

# 2026-06-21 review diagram-convention PR

Independent review of PR #25 (diagram convention → cos-tools baseline) before merge. A fresh sub-session — **not** the author session — reviews for consistency across the three scaffold skills and verifies every Mermaid diagram is syntactically correct, **consulting Mermaid's official online documentation** while reviewing (per user instruction). Orchestrator drives; findings feed the merge decision.

## Goal

Catch any inconsistency or incorrect Mermaid before merge: (1) do the 7 snippet-library diagrams + the Sub-plan stub parse correctly against current Mermaid syntax; (2) is the convention described consistently across cos-init / cos-onboard / cos-upgrade / HISTORY (handbook filename, wikilink, snippet-type list, the task-local-neighborhood rule).

## What

- **Target:** PR #25 on `cos-tools` (branch `2026-06-21-diagram-convention`), read-only review.
- **tmux:** `cos-review` (independent of the live author session `cos-tools`).
- **Web:** must WebFetch/WebSearch Mermaid docs (mermaid.js.org) for each diagram type's grammar.

## How

1. Launch a plain `claude` review session in `cos-tools`.
2. Seed: pull the PR diff, extract every ```mermaid block, validate each against official docs, run the consistency sweep.
3. Report a structured verdict (PASS / issues) back to the orchestrator.
4. Orchestrator relays to user; drives fixes via the author session if issues found.

## Findings

_(pending)_

## Reference

- PR #25 — https://github.com/johnbie/cos-tools/pull/25
- [[Diagrams in Plans and Docs]]
- [[2026-06-21 ship diagram-convention to toolkit]]
