---
type: vault-root
tags: [vault, index]
created: 2026-06-12
status: active
---

# Chief of Staff - Office

This vault is both the knowledge base and the orchestration hub for the `cos-tools` project — the toolkit for building and maintaining Chief-of-Staff Obsidian vaults. It coordinates Claude Code sub-sessions running inside the sibling repos and keeps the project's decisions, plans, and session records in one place.

## Repos

Per-repo notes live under `Repos/`. Each note describes the repo's purpose, structure, and integration points.

- [[cos-tools]] — Claude Code skills toolkit: `cos-init`, `cos-add-repo`, `cos-onboard`, `cos-upgrade`, and the `install.sh` that wires them into `~/.claude/skills/`.
- [[skills]] — public, agent-agnostic Agent Skills collection (coding standards, design diagnosis, agentic-CLI onboarding); first skill `repo-doctor`.
- [[the-iron-court]] — writing: a guide/book on building an AI orchestration harness; the public, teach-it-yourself sibling of the CoS pattern.
- [[jangwonlee]] — code: the Jangwon Lee personal website (Next.js + Payload + Stripe) at jangwonlee.ca; greenfield, built in phases.

## Calendar

Current period at each level. Clicking a wikilink creates the note from the matching template if it doesn't exist yet.

- [[2026-06-12]] — today
- [[2026-W24]] — this week
- [[2026-06]] — this month
- [[2026-Q2]] — this quarter
- [[2026]] — this year

## Active projects

- [[Personal Site]] — self-hosted Next.js + Payload site: home page, content-managed landing pages with Stripe payment flows, blog, and other dynamic features. *(Pending — idea stage.)*

## Areas

*None yet. New areas get added when identified.*

## How this vault works

- **Conventions** — `CLAUDE.md` at the vault root. Read it first in every session.
- **Daily logging** — `Calendar/Daily/` (Daily Notes plugin opens today's note using `Templates/Daily.md`).
- **Orchestration** — Claude sessions inside this vault act as orchestrator and spawn sub-sessions in the sibling repos via tmux.
- **Sub-session records** — `Sessions/`; archived to `Sessions/Archive/` when a sub-session ends.
- **Role files** — `Agents/` holds the three Claude Code subagents: [[planner]], [[coder]], [[writer]]. Run `./bootstrap.sh` to symlink them into `.claude/agents/` so Claude Code discovers them.

## Reference

-
