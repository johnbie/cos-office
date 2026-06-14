---
type: plan
tags: [personal-site, scaffold, orchestration, sub-plan]
created: 2026-06-14
created-at: 2026-06-14T12:31:00-07:00
status: completed
completed: 2026-06-14
parent: "[[Personal Site]]"
affects: [Personal Site]
estimate-hours: 1-2
---

# 00 Scaffold and Register

> **Done 2026-06-14.** Repo created at `/mnt/d/cos/jangwonlee`, private remote `git@github.com:johnbie/jangwonlee.git`, genesis commit `727e219` (README + `.gitattributes` + `AGENTS.md`, LF-verified). Registered as `SITE` (vault commit `4170ea1`): repo note is `Repos/jangwonlee/jangwonlee.md` (titled `jangwonlee`, **not** "Personal Site" — that title belongs to the project profile; wikilink titles must be unique). `bootstrap.sh` wired `coder` into the repo's gitignored `.claude/`. `AGENTS.md` `## Requirements` lists the agreed skills + MCP scoped `Default agents: claude`; the MCP servers (Stripe/Payload/Context7/Playwright) are expected gaps until their phases. Next: sub-plan `01`.

Stand up the repo and bring it under vault orchestration. No application code and **no PR** — this is the precondition for every PR sub-plan: there must be a repo with a `main` branch, a remote, a vault `Repos/` note, a repo code, and `coder` wiring before any feature branch can be cut. Mirrors the orchestration setup the other siblings went through (`cos-add-repo` + `bootstrap.sh`).

## What this sub-plan delivers

- A new repo directory beside the vault: `/mnt/d/cos/jangwonlee` (working name; the site is "Jangwon Lee").
- A **private** GitHub remote on the SSH convention (`git@github.com:johnbie/jangwonlee.git` or chosen name) — personal site, posture private until/unless decided otherwise ([[repo-posture]]).
- A genesis commit on `main`: `README.md` + `.gitattributes` (`* text=auto`, `*.sh text eol=lf`, binary rules) so the very first checkout is LF-correct on this WSL drive. No app code yet — `01` adds the Next app on a branch.
- Vault registration via `cos-add-repo`: `Repos/jangwonlee/jangwonlee.md` repo note (`kind: code`; titled `jangwonlee` to keep wikilink titles unique vs the "Personal Site" project profile), repo code **`SITE`**, threaded into `CLAUDE.md` (layout + Repo codes + Repo skills tables) and the root note.
- `bootstrap.sh` re-run so `coder` is installed into the new repo's `.claude/` (registered sibling).
- An `AGENTS.md` in the new repo with a `## Requirements` section carrying the tooling block from [[Personal Site]] § Agent tooling, scoped `Default agents: claude`, so `agent-doctor` can verify equipment.

## What this sub-plan does NOT do

- **No Next.js / Payload / app code** — that is `01` and `02`, on branches off the `main` this step seeds.
- **No remote-affecting work beyond creating the repo** — no deploy, no Stripe/Payload account setup.
- **No public exposure** — repo is private; the live site at `jangwonlee.ca` comes via `03`.

## How the session proceeds

This is orchestrator + a short setup, not a long `coder` sub-session:

1. Create the repo dir, `git init`, author `README.md` + `.gitattributes`, genesis commit on `main`.
2. Create the private GitHub remote (`gh repo create`), push `main`.
3. Run `/cos-add-repo`: pick the new sibling, assign code `SITE`, author the repo note, thread `CLAUDE.md` + root note. Commit to the vault.
4. Re-run `./bootstrap.sh`; confirm the new repo flips from `Skipped:` to a wired sibling and `coder` lands in its `.claude/`.
5. Author `AGENTS.md` `## Requirements` from the [[Personal Site]] tooling block; commit in the repo.
6. Run `agent-doctor` against the new repo; confirm EQUIPPED (or note which MCP servers still need configuring — Stripe/Payload/Context7 may be expected gaps until set up).

## Acceptance criteria

- Repo exists beside the vault with a private remote; `main` has the genesis commit (README + `.gitattributes`, LF checkout verified).
- `Repos/Personal Site/` note exists with code `SITE`; `CLAUDE.md` and root note updated and committed.
- `bootstrap.sh` reports the repo as a wired sibling; `coder` present in its `.claude/agents/`.
- `AGENTS.md` `## Requirements` lists the agreed MCP + skills, scoped to `claude`.
- `agent-doctor` runs against the repo and reports status (EQUIPPED, or a clear gap list for not-yet-configured MCP servers).

## Reference

- [[Main Plan]]
- [[Personal Site]]
- [[repo-posture]]
- [[01 App Skeleton]]
