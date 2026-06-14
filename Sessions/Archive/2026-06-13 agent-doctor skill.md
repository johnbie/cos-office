---
type: session
tags: [session]
created: 2026-06-13
created-at: 2026-06-13T20:05:00-07:00
status: done
host-repo: skills
tmux-session: cos-skills
claude-conversation-id: (none — --dangerously-skip-permissions writes no JSONL)
started: 2026-06-13T20:10:00-07:00
---

# 2026-06-13 agent-doctor skill

Record of one tmux Claude sub-session launched by the orchestrator. Implements the `agent-doctor` skill in the `skills` repo.

## Goal

Add a new skill `agent-doctor` to the `skills` repo: a read-only, cross-agent check that the *agent* is equipped for a repo's work — it has the required **skills** installed and the required **MCP servers** configured. One branch, one PR.

## Design (decided with the user, 2026-06-13)

- **Family:** third "-doctor" skill. `repo-doctor` checks the repo's toolchain; `cos-doctor` (in `cos-tools`) checks the CoS orchestration layer; `agent-doctor` checks the agent's own equipment (skills + MCP). Each names the others as non-goals.
- **Source of truth (what's "necessary"):** the *target repo* declares it, in a **`## Requirements` section in its `AGENTS.md`** — listing required skills and required MCP servers. `agent-doctor` reads that declaration and checks reality against it. No inference, no guessing. (Mirrors how `repo-doctor` reads the repo's own manifests.)
- **Detection covers (cross-agent from day one):** Claude Code, Codex CLI, Cursor. For each agent **that is installed on the machine**, check whether the declared skills are present and the declared MCP servers are configured. An agent that isn't installed is reported as "not installed — skipped", never a failure.
- **Read-only, tool-agnostic** — like `repo-doctor`: runs detection/status commands only, never installs a skill, runs a login flow, or edits anything. Reports installed / configured / missing, each gap paired with the exact fix command. Don't stream raw command output; synthesize a report.
- **Relationship to cos-doctor:** separate, general skill living in `skills`. cos-doctor stays the CoS-orchestration superset; minor MCP-check overlap is accepted. Do not couple them now.
- **Scope confirmed:** this does not broaden the repo — `agent-doctor` is just another `SKILL.md` in the existing "agentic-CLI onboarding" strand alongside `repo-doctor`. The repo stays a collection of skills.

### Open research the sub-session must resolve before hardcoding paths

The cross-agent storage locations must be *verified*, not assumed (the skill's value is accurate detection):

- **Claude Code** — skills: `~/.claude/skills/<name>/SKILL.md` and project `.claude/skills/`; MCP: `claude mcp list` (and/or `~/.claude.json` / project `.mcp.json`). These are known; confirm.
- **Codex CLI** — skills location + MCP config (likely `~/.codex/config.toml`). **Verify** the actual paths/format before relying on them.
- **Cursor** — skills location + MCP config (`mcp.json`, project `.cursor/mcp.json` and/or global). **Verify.**
- If a location can't be confirmed for an agent, degrade gracefully and say so in the report rather than guessing.

### Strawman `## Requirements` declaration format (sub-session may refine)

```markdown
## Requirements

Agent equipment this repo's work assumes. Checked by `agent-doctor`.

### Skills
- `repo-doctor` — toolchain readiness (source: github.com/johnbie/skills)

### MCP servers
- `github` — PR / issue operations
```

### Follow-on (not this PR unless trivial)

- Update the repo `README.md`: list `agent-doctor` under the skills, and adjust the "Planned" line (the user has pivoted away from ddd-diagnose/pattern-diagnose/refactor for now toward this readiness skill).

## Bootstrap

(The exact seed prompt pasted as the sub-session's first message — see launch step.)

## Coordination back to CoS

- **PR #1 opened:** https://github.com/johnbie/skills/pull/1 — "Add agent-doctor skill: cross-agent check of declared skills + MCP servers". 4 files, +214/-1 (`skills/agent-doctor/SKILL.md` +155, `agent-doctor/README.md` +56, repo `README.md` + `skills/README.md` listing updates). Not merged.
- Path verification done: Claude Code + Cursor confirmed via CLI help; **Codex CLI not installed on this machine** — `.agents/skills` (OpenAI docs) vs `.codex/skills` (third-party) ambiguity unresolved on disk, so the skill checks **both** and reports whichever it finds.
- **Two decisions surfaced for orchestrator/user:**
  1. The `## Requirements` format is a strawman no repo uses yet — including `skills` itself (no `AGENTS.md`). The skill is inert until a repo opts in. Sub-session suggests dogfooding by adding `## Requirements` to this repo's own `AGENTS.md`.
  2. Codex column wants a live re-verify on a machine with Codex installed before fully relied on.

## Termination

**DONE.** PR #1 merged (squash `48d2b95`), branch deleted, local `skills` main synced. tmux session `cos-skills` killed.

- Shipped `skills/agent-doctor/` (SKILL.md + README), README listings updated, and **dogfooded** the convention: added repo-root `AGENTS.md` with a Skills-only `## Requirements` declaring `repo-doctor` + `agent-doctor` (no MCP — this repo's Markdown/Bash/git/gh work needs none). Three commits: skill, README refresh, dogfood.
- **Carry-forward:** Codex skills-path ambiguity (`~/.agents/skills` per OpenAI docs vs `~/.codex/skills` third-party) is handled by checking both, but wants a live re-verify on a machine with Codex installed. Noted in the daily's open threads.
- No handoffs created.
