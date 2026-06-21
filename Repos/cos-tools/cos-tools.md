---
type: repo
tags: [repo, cos-tools]
created: 2026-06-12
status: active
repo-path: ../cos-tools
repo-code: TOOLS
kind: other
language: Bash
---

# cos-tools

This is the toolkit that builds and maintains Chief-of-Staff Obsidian vaults — the same toolkit that created and orchestrates this vault. It contains four Claude Code skills (`cos-init`, `cos-add-repo`, `cos-onboard`, `cos-upgrade`) plus an `install.sh` that wires them into `~/.claude/skills/`. The primary artifact is a set of skill directories consumed directly by Claude Code sessions; there is no compiled output, no test suite, and no application runtime.

## What

```
cos-tools/
├── install.sh          # install (symlink or copy) any/all skills into ~/.claude/skills/
├── README.md           # project overview and install instructions
└── skills/
    ├── cos-init/       # scaffold a new CoS vault alongside sibling repos
    ├── cos-add-repo/   # register a new sibling into an existing vault
    ├── cos-onboard/    # integrate the CoS pattern into an existing knowledge base
    └── cos-upgrade/    # bring an existing vault up to the current baseline
```

Each skill under `skills/<name>/` contains:
- `SKILL.md` — the skill definition read by Claude Code (trigger conditions, instructions, step-by-step flow).
- `authored-prompts/` — LLM prompt files loaded at specific steps within the skill (e.g. `claude-md.md`, `agents.md`, `repo-stub.md`).
- `templates/` — static files copied verbatim into new vaults (`.obsidian/` config, `.gitignore`, `.gitattributes`, Obsidian note templates).
- `README.md` — human-facing documentation for that skill.

**Install modes:**
- Symlink (default): `./install.sh` — skill folders symlinked into `~/.claude/skills/`. Updates flow through `git pull`.
- Copy: `./install.sh --copy` — snapshot pinned at the current commit. Re-run to refresh.
- Single skill: `./install.sh cos-init` — installs one skill plus any co-install dependencies (`cos-upgrade` requires `cos-init`).

**No build step.** There is nothing to compile or test in an automated sense. Validation is manual: install the skills and run them in a Claude Code session against a test vault.

## How

**Making changes to a skill:**
1. Edit files under `skills/<name>/` directly in this repo.
2. If skills are symlinked (default install), changes are live immediately — no reinstall needed.
3. If skills were copied, re-run `./install.sh --copy <name>` to refresh the copy.

**Testing a skill change:**
- Create a scratch vault: `mkdir /tmp/test-vault && cd /tmp/test-vault` and invoke the skill from a Claude Code session there.
- For `cos-upgrade` changes, diff against a known scaffold to confirm the delta logic is correct.

**Adding a new skill:**
1. Create `skills/<new-skill>/` with at minimum a `SKILL.md`.
2. Add any authored-prompts and templates subdirectories as needed.
3. The install script auto-discovers all `skills/*/` directories containing a `SKILL.md` — no script changes needed to add a new skill.

**Dependency note:** `cos-upgrade` diffs against the `cos-init` baseline. It requires `cos-init` to be installed alongside it. The install script enforces this automatically.

**Integration points:** None with other sibling repos — `cos-tools` is standalone. It writes into `~/.claude/skills/` on the user's machine; it has no runtime dependencies on this vault or any other repo.

## Reference

- [[cos-office]] — this vault, orchestrated by these skills
- [[Sub-session Ping-back Pattern]] — adoption-candidate orchestration pattern from soci-guild
