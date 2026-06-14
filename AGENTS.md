# AGENTS.md

Guidance for CLI coding agents working in this vault. `cos-office` is the Chief-of-Staff knowledge base and orchestration hub; the work here is authoring Markdown notes and driving Claude Code sub-sessions in the sibling repos, using the cos-* orchestration skills. (See `CLAUDE.md` for the full conventions; this file declares only the agent equipment that work assumes.)

## Requirements

Agent equipment this vault's work assumes. Checked by `agent-doctor`. (Distinct from `CLAUDE.md` § Dependencies, which `cos-doctor` checks — CLI tools + MCP servers for the orchestration environment.)

Default agents: claude

This vault is orchestrated only by Claude Code, so every requirement below is Claude-only — `agent-doctor` won't flag them as missing for Cursor/Codex.

### Skills
- `cos-add-repo` — register a new sibling repo into the vault (source: github.com/johnbie/cos-tools)
- `cos-onboard` — onboard the CoS pattern into an existing knowledge base (source: github.com/johnbie/cos-tools)
- `cos-upgrade` — bring the vault up to the current cos-tools baseline (source: github.com/johnbie/cos-tools)
- `cos-doctor` — vault orchestration readiness check (source: github.com/johnbie/cos-tools)
- `agent-doctor` — check an agent is equipped (skills + MCP) for a repo's work (source: github.com/johnbie/skills)
