# Skills

Repo and project skills this vault uses — Claude Code skills that live in the vault and get wired into `.claude/skills/` by `bootstrap.sh`, exactly the way `Agents/` role files are wired into `.claude/agents/`.

This folder starts empty. Add a skill here when the vault (or one of its sibling repos) needs one — for example a style-checker the code-executor must run, or a project-specific authoring skill.

## How skills map to `.claude/skills/`

Each skill is a subfolder holding a `SKILL.md` (plus any supporting files). On `bash bootstrap.sh`:

- **Every** `Skills/<name>/` is installed into this vault's own `.claude/skills/<name>/`, so the orchestrator session can use it.
- A skill whose `SKILL.md` frontmatter carries the line `cos-install: sibling` is **also** installed into every **registered** sibling repo's `.claude/skills/<name>/` (a sibling is registered when the vault has a `Repos/<name>/` note for it; unregistered adjacent repos are left untouched). This is how a repo's *required* skills (see `CLAUDE.md` § Repo skills) physically reach the repo where the code-executor's skill gate checks for them.

A skill with no `cos-install:` line is vault-only — the default. The mapping is automatic: there is no list to maintain. Add a skill (and tag it if it belongs in siblings), re-run `bootstrap.sh`, and restart the session.

`.claude/` is gitignored, so these links are per-machine: re-run `bash bootstrap.sh` after cloning, pulling vault updates, or adding a skill.
