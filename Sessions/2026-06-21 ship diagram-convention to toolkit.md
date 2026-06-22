---
type: session
tags: [session, ship-to-toolkit, diagrams, cos-tools]
created: 2026-06-21
created-at: 2026-06-21T20:35:00-07:00
status: running
repo: TOOLS
host-repo: cos-tools
tmux: cos-tools
conversation-id: 8ee7785d-2cf6-4960-8b0d-feaa2fe85048
---

# 2026-06-21 ship diagram-convention to toolkit

Ship the vault-proven Mermaid diagram convention (office commits `12cb8a9` + `5b95edd`) into the `cos-tools` scaffold baseline so new vaults (`cos-init`), existing vaults (`cos-upgrade`), and onboarded vaults (`cos-onboard`) all inherit it. Runs as a `coder` tmux sub-session opening one PR from `origin/main`; **merge is the user's call**.

## Goal

Thread the diagram convention through `cos-init` (static handbook template + Scaffold-step copy bullet + Sub-plan template `## Diagram` section + authored CLAUDE.md/agents specs), `cos-init/HISTORY.md` (one delta row), `cos-onboard` (Phase 5 self-contained install), and `cos-upgrade` (Phase 2 detect + Phase 4 apply).

## What

Mixed-mechanism ship:

- **Static template — NEW** `cos-init/templates/Handbooks/Diagrams in Plans and Docs.md` — verbatim copy of the office handbook, de-hardcoded: drop the `[[Multi-Orchestrator Ping-back]]` Reference bullet (vault-specific). No `/mnt/d/cos` paths present.
- **Static template — EDIT** `cos-init/templates/Templates/Sub-plan.md` — add the `## Diagram` section (between `## Tasks` and `## Verification`).
- **cos-init `SKILL.md` Scaffold step 3** — add a copy bullet for `templates/Handbooks/`; ensure the `Handbooks/` dir is created. Sweep for now-wrong "Handbooks/ starts empty" claims.
- **Authored** `cos-init/authored-prompts/claude-md.md` — add the "diagram when non-trivial" paragraph spec to § Documentation conventions.
- **Authored** `cos-init/authored-prompts/agents.md` — add diagram guidance spec for planner / writer / coder.
- **`cos-init/HISTORY.md`** — one `## Changed defaults` row; Notes states staleness rule + customization carve-out.
- **`cos-onboard` Phase 5** — self-contained install (mirror content, localize to vault's real names).
- **`cos-upgrade`** — Phase 2 detect clause + Phase 4 apply step (not HISTORY-only).

## How

1. Launch `coder` in `cos-tools` tmux; branch `2026-06-21-diagram-convention` off `origin/main`.
2. Edits grouped one commit per skill touched.
3. Verify (Step 7 checklist): no hardcoded vault paths, stale claims fixed, HISTORY both-clauses, cos-upgrade detect+apply, cos-onboard self-contained.
4. `gh pr create --body-file` — the only remote-affecting step. Orchestrator verifies; user merges.

## Findings

_(pending)_

## Reference

- [[Diagrams in Plans and Docs]]
- [[cos-skillsmith]] — canonical ship example
- Office commits `12cb8a9`, `5b95edd`
