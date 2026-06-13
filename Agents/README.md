# Agents

This folder holds the three sub-session bootstrap prompts for the Chief of Staff - Office vault.

| File | Role |
|---|---|
| [[planner]] | Plan Sequencer — reads project plans and writes task files into the queue |
| [[coder]] | Code Executor — picks up code tasks, implements them as commits in the host repo, manages PRs |
| [[writer]] | Vault Documentor — picks up `VAULT`-tagged tasks and produces vault documents |

These are **sub-session bootstrap prompts**, not in-process subagents. The orchestrator pastes the content of one of these files into a fresh tmux Claude session as its first message. The sub-session then operates entirely within that role's scope until it reports `DONE` or `FAILED`.

Project-specific details (repo codes, branch conventions, skill requirements) live in `CLAUDE.md` at the vault root, not here. When these role files reference project context, they point at `CLAUDE.md` rather than duplicating it.
