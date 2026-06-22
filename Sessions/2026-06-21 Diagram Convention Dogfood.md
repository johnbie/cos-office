---
type: session
tags: [session, dogfood, diagrams, planning]
created: 2026-06-21
created-at: 2026-06-21T20:05:00-07:00
status: running
repo: VAULT
tmux: cos-dogfood
conversation-id: 903046f9-bc82-4e41-be21-ceaae1120b6a
---

# 2026-06-21 Diagram Convention Dogfood

Dog-food the Mermaid diagram convention landed in `12cb8a9` (CLAUDE.md § Documentation conventions + planner/writer/coder + Sub-plan template + [[Diagrams in Plans and Docs]]). A CoS session is launched **inside the vault** so it loads the updated `CLAUDE.md`, then asked to run the planning flow on a throwaway feature with non-linear task ordering. The session is **not told to make diagrams** — the test is whether an agent following the updated conventions produces Mermaid unprompted. Orchestrator (this session) drives it on the user's behalf.

## What

- **Target:** the vault itself (`/mnt/d/cos/cos-office`), launched as a contained orchestrator session.
- **tmux:** `cos-dogfood`
- **Test feature (throwaway):** a `cos-linkcheck` skill that finds broken wikilinks — chosen because its tasks have non-linear dependencies (parser → resolver → {report, CLI}), so a dependency `flowchart` is unambiguously warranted.
- **Test project folder:** `Projects/Pending/Diagram Dogfood/` (disposable; deleted after inspection).
- **Constraint given to the session:** create the Main Plan + one Sub-plan (using the template) and run the planning flow to sequence tasks; **do not commit**; do not launch further tmux sessions.

## How

1. Launch `claude` in `cos-dogfood` tmux session, cwd `/mnt/d/cos/cos-office`.
2. Paste bootstrap prompt (planning ask, no mention of diagrams).
3. Poll; when planning completes, inspect plan/sub-plan/task files for Mermaid blocks.
4. Verdict: did the convention surface diagrams via (a) the Sub-plan template path and (b) the planner subagent path?
5. Clean up the throwaway project; record findings here and feed into the Phase 2 `cos-ship-to-toolkit` decision.

## Findings

_(pending)_

## Reference

- [[Diagrams in Plans and Docs]]
- Commit `12cb8a9` — Mermaid convention
