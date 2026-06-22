---
type: session
tags: [session, review, diagrams, cos-tools]
created: 2026-06-21
created-at: 2026-06-21T21:05:00-07:00
status: archived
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

**VERDICT: PASS-WITH-NITS — zero must-fix.** Independent review session verified every diagram against official mermaid.js.org docs *and* the actual Mermaid jison grammar sources (no `mmdc` installed; doc + grammar verification as instructed).

**Diagrams — all 7 types + the Sub-plan stub: OK.** Reviewer hard-checked the risky cases:
- `gantt` section title with parentheses `(deferred)` — valid per gantt.jison.
- `erDiagram` unquoted hyphenated label `composed-of` — valid (role-label token allows `-`).
- `classDiagram` reversed inheritance `--|>` — valid (relations parse both directions); `Block[]` array type parses (member token permits `[]`, renders as literal text).
- `flowchart`/`sequenceDiagram`/`stateDiagram-v2`/`gitGraph` — all valid.

**Consistency — none found (clean).** Handbook filename + wikilink identical across all three skills + HISTORY; the 7 types enumerated identically and in order; the task-local-neighborhood refinement consistent in handbook + cos-init/cos-onboard/cos-upgrade; Excalidraw/Canvas-human-only + Charts/Dataview-deferred framing consistent; cos-upgrade has both Phase-2 detect and Phase-4 apply; cos-onboard self-contained; all cross-references resolve; handbook frontmatter well-formed.

**Nice-to-have (cosmetic, no must-fix):**
1. Handbook template carries a fixed `created`/`created-at` that cos-init copies verbatim → every future vault shows the same date. (Note: the reviewer's `{{date}}` suggestion wouldn't work — the handbook is copied as a finished doc, *not* run through the Templater plugin, so `{{date}}` would land literally. Real options: leave as-is = documents baseline-entry date (defensible), or have cos-init stamp the scaffold date.)
2. `classDiagram` uses `Block[]` rather than Mermaid's generic idiom `~Block~`. Renders fine; `Block[]` is arguably clearer. Stylistic only.

Recommendation to user: **merge as-is**; both nits are cosmetic and defensible.

## Termination

Review delivered (PASS-WITH-NITS). User accepted the recommendation and merged PR #25 as-is (squash `3309c54`). Both cosmetic nits left in place by decision. `cos-review` tmux session killed.

## Reference

- PR #25 — https://github.com/johnbie/cos-tools/pull/25
- [[Diagrams in Plans and Docs]]
- [[2026-06-21 ship diagram-convention to toolkit]]
