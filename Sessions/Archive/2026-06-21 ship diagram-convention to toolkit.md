---
type: session
tags: [session, ship-to-toolkit, diagrams, cos-tools]
created: 2026-06-21
created-at: 2026-06-21T20:35:00-07:00
status: archived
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

**PR #25 opened — https://github.com/johnbie/cos-tools/pull/25** (10 files, +221/−9). Awaiting user merge.

Orchestrator independent verification — all pass:
- No `/mnt/d/cos/cos-office` or vault-specific absolute paths in the diff (0 matches).
- `[[Multi-Orchestrator Ping-back]]` dropped from the shipped handbook template; generic Mermaid/Obsidian URLs kept.
- `cos-init/templates/Handbooks/Diagrams in Plans and Docs.md` — full 173-line handbook, all 7 snippet types, de-hardcoded.
- `cos-init/templates/Templates/Sub-plan.md` — `## Diagram` section added between `## Tasks` and `## Verification`.
- `cos-init/SKILL.md` Scaffold step 3 — copy bullet for `templates/Handbooks/`; "Handbooks/ ships empty" claim updated.
- `cos-init/authored-prompts/claude-md.md` + `agents.md` — diagram specs added.
- `cos-init/HISTORY.md` — one `## Changed defaults` row; Notes states both the staleness rule and the customization carve-out.
- `cos-upgrade/SKILL.md` — **both** a Phase-2 detect clause and a 4-step Phase-4 apply (copies handbook from cos-init baseline, surgical CLAUDE.md/agent/Sub-plan edits, localized, commit `cos-upgrade: add diagram convention`).
- `cos-onboard/SKILL.md` (+ its own `authored-prompts/`) — self-contained Phase-5 step 2b, localized to the vault's real names; threaded into Required-additions and commit-units lists.
- Refinement (task-local dependency neighborhood) carried through to both cos-upgrade and cos-onboard.

Trivial note (non-blocking): the shipped handbook template keeps a fixed `created-at` timestamp — acceptable for a verbatim-copied static template; it stamps when the convention entered the baseline.

Sub-session `cos-tools` left alive (idle at prompt) pending merge, in case revisions are requested.

## Termination

PR #25 reviewed (independent session, PASS-WITH-NITS, zero must-fix — see [[2026-06-21 review diagram-convention PR]]) and **merged** by the user as-is, squash `3309c54` on `cos-tools` `main`; branch `2026-06-21-diagram-convention` deleted. The diagram convention is now in the toolkit baseline: `cos-init` scaffolds it, `cos-upgrade` migrates to it, `cos-onboard` installs it self-contained. `cos-tools` tmux session killed. Manifest stamp unchanged — this ship is docs + a static template + skill prose, not a folder-map/role change.

## Reference

- [[Diagrams in Plans and Docs]]
- [[cos-skillsmith]] — canonical ship example
- Office commits `12cb8a9`, `5b95edd`
