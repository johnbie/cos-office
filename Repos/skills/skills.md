---
type: repo
tags: [repo, skills]
created: 2026-06-13
status: active
repo-path: ../skills
repo-code: SKILLS
kind: other
language: Bash / Markdown
---

# skills

A personal, **public** collection of opinionated Agent Skills — the conventions, standards, and workflows the user wants a CLI coding agent to follow in their repos. Skills are plain `SKILL.md` folders, so they work across Claude Code, Codex CLI, Cursor, and any agent that reads the Agent Skills format. This is a deliberately general-purpose, agent-agnostic sibling of [[cos-tools]]: nothing here assumes a Chief-of-Staff vault or any orchestration setup. The primary artifact is a set of skill directories consumed directly by CLI agent sessions; like `cos-tools`, there is no compiled output, test suite, or runtime — hence `kind: other` despite the shell installer.

## What

```
skills/
├── install.sh          # symlink (or --copy) any/all skills into ~/.claude/skills/
├── README.md           # project overview, three-strand vision, install instructions
├── .gitattributes      # *.sh eol=lf
└── skills/
    └── repo-doctor/    # read-only repo toolchain + dev-flow readiness check
        ├── SKILL.md
        └── README.md
```

Three intended strands, all delivered as skills:

1. **Coding standards & conventions** — how the user wants code written and structured, encoded so an agent applies them by default. Source-of-truth docs are planned for a `standards/` area; skills reference them rather than hardcoding rules.
2. **Refactoring & design diagnosis** — skills that read a codebase and report (then, separately, *apply*) improvements. Planned: `ddd-diagnose` and `pattern-diagnose` (read-only audits) feeding a `refactor` (apply) skill.
3. **Agentic-CLI onboarding** — moving by-hand work (commits, PRs, DB queries, migrations) into the agent loop. **`repo-doctor`** is the first: given any repo, it infers the toolchain from the repo's own manifests (`package.json`, `pyproject.toml`/`uv.lock`, `sfdx-project.json`, `Cargo.toml`, `go.mod`, …) and checks that toolchain plus dev-flow tools (`git`, `gh`). Read-only — reports installed / version / authenticated / missing, each gap paired with a fix command.

**Deliberate split from `cos-tools`:** `repo-doctor` (here) is repo-local and agent-agnostic — toolchain readiness for one repo. `cos-doctor` (in `cos-tools`) is the CoS orchestration layer — `tmux`/`claude`/MCP. Each names the other as a non-goal.

## How

**Adding a skill:** create `skills/<name>/` with at minimum a `SKILL.md`; `install.sh` auto-discovers any `skills/*/` containing a `SKILL.md` — no script edit needed.

**Install:** `./install.sh` symlinks every skill into `~/.claude/skills/` (updates flow through `git pull`); `./install.sh <name>` for one; `./install.sh --copy` pins a snapshot, stamping the source commit into `<skill>/.installed-from`. The script only touches what it installed itself (checks for its own symlinks / `.installed-from` marker before replacing).

**Validation:** manual — install a skill and invoke it from an agent session against a real repo. No build or automated test.

**Remote / publishing:** **public** repo (contrast `cos-tools`, which is private) at https://github.com/johnbie/skills, pushed 2026-06-13. `origin` uses SSH (`git@github.com:johnbie/skills.git`) — HTTPS push fails in this WSL setup because the `gh` credential helper needs a TTY. Target platform is WSL Linux first.

**Integration points:** standalone, like `cos-tools` — no runtime dependency on this vault or any sibling. It writes into `~/.claude/skills/` on the user's machine. Within the vault, it is orchestrated the same way as any sibling: sub-sessions run against it under the conventions in `CLAUDE.md`. License: not yet specified.

## Reference

- [[cos-tools]] — sibling toolkit; CoS-specific, private. `cos-doctor` there is the orchestration-layer counterpart to this repo's `repo-doctor`.
- [[cos-office]] — this vault, which orchestrates development of these skills.
-
