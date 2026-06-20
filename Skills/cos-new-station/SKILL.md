---
name: cos-new-station
description: Scaffold a new "station" in a CoS vault — a functional sub-session scoped by a job-to-be-done plus its own MCP servers, the sibling of a repo session. Invoke from the orchestrator session when the user wants to add a station / "desk" / workstation (e.g. "create a station for X", "new desk for Y"), set up a scoped-MCP session, or stand up a repeatable role that is not tied to a code repo. Creates Stations/<name>/ (CLAUDE.md persona+SOP + mcp.json), wires the folder map / manifest / gitignore, and prints the --strict-mcp-config launch command. Tool-agnostic; works for any MCP server, with a documented browser-station pattern.
---

# cos-new-station

Scaffold a **station**: a functional "desk" the vault launches as a sub-session, scoped by a job-to-be-done and its own MCP servers rather than by a code repo. Where `Repos/<repo>/` defines a code repo and a repo session runs inside it, `Stations/<Name>/` defines a mandate and a station session runs that mandate with only the tools that mandate needs. This skill's job is narrow: author the station's two files, idempotently wire the `Stations/` convention into the vault's enumeration surfaces, and print the exact launch command — then stop. Launching and driving the sub-session is the orchestrator's job, governed by the vault `CLAUDE.md`.

This skill is **additive**. If the cwd isn't a CoS vault, redirect to `cos-init` (fresh scaffold) or `cos-onboard` (integrate the pattern). Register **one station per invocation**; for several, run the flow to completion (through commit) for each so each lands its own commit.

The crux of the whole pattern — encode it, don't paraphrase it away: a project-scoped `.mcp.json` resolves to the **git root**, not subfolders, so a per-station `mcp.json` does **not** auto-load. The station is launched with `--mcp-config ./mcp.json --strict-mcp-config` so its session gets **only** its own MCP servers — nothing from the vault root or global config leaks in, and the station's tools never leak out into other sessions. Everything below exists to make that one launch command correct and reproducible.

## Pre-flight (validate the vault)

Before asking anything:

1. **Confirm the cwd is a CoS vault.** `CLAUDE.md` at the vault root is a hard requirement — missing → surface and stop (suggest `cos-init` for an empty-ish folder, `cos-onboard` for an existing knowledge base).
2. **Locate the edit targets** for the convention wiring (all may already exist from a prior station — that's expected, the wiring is idempotent):
   - The `Stations/` folder-map row in `CLAUDE.md` § Vault folder layout.
   - The `stations: <folder>` line under `folders:` in `.cos-manifest.yml`.
   - The `Stations/*/.env` and `Stations/*/mcp.local.json` patterns in `.gitignore`.
   - `Stations/README.md` (the convention doc). Present in a vault that has had any station; if absent, the first station added it — recreate it from the shape in [Wire the Stations convention](#wire-the-stations-convention-idempotent).
3. **Check git state.** Run `git status`. A dirty tree doesn't block (the final commit stages specific paths only), but report uncommitted changes so this commit isn't mentally attributed someone else's in-flight work.

## Inputs (ask the user)

1. **Station name.** Proper case, spaces allowed (e.g. `Lead Research`). Becomes the folder `Stations/<Name>/` and the H1 `# Station: <Name>`. Must be unique among existing `Stations/*/` folders and unambiguous as a wikilink across the vault (note titles must stay unique — CLAUDE.md § Working in the vault).
2. **One-line mandate.** The job-to-be-done — what this desk produces. Drives the persona and the `## What this station does` section. Press for specifics (input → output) rather than accepting a vague label.
3. **MCP server(s).** Which MCP servers scope this station, and for each: launch command/args (or URL for an HTTP server), and any secrets. This is **arbitrary** — `chrome-devtools` is one case, not the template. A station may scope an Atlassian server, a database MCP, a Slack server, several at once, or a single read tool. If the user names a capability rather than a server ("I want it to read Jira"), help them map it to a concrete MCP server config.

If the mandate is a browser / web-reading desk, also read [The browser-station pattern](#the-browser-station-pattern-optional) and fold its guardrails + bootstrap exception into the authored `CLAUDE.md`. Do not apply it to non-browser stations.

## Scaffold the station

Create `Stations/<Name>/` (directory name = the station name, original casing and spaces). Then author its two files.

### 1. `Stations/<Name>/mcp.json`

The scoped MCP config — a single `mcpServers` object holding only this station's servers. Match the structure of a Claude Code MCP config:

```json
{
  "mcpServers": {
    "<server-id>": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "<package>@latest", "<flags>"]
    }
  }
}
```

HTTP/SSE servers use `"type": "http"` (or `"sse"`) with a `"url"` instead of `command`/`args`.

**Secrets.** `mcp.json` supports `${VAR}` and `${VAR:-default}` expansion in `command`, `args`, `env`, `url`, and `headers`. Default path: **commit `mcp.json` with `${VAR}` references** and put the real values in a gitignored `Stations/<Name>/.env`. Only when a secret genuinely can't be an env var, commit a placeholder `mcp.example.json` instead and gitignore the real `mcp.json` (the `Stations/*/mcp.local.json` pattern covers a local override). A server with no secrets (like `chrome-devtools`) just gets a plain committed `mcp.json`.

Tell the user which env vars their `.env` must define if you used any `${VAR}` refs.

### 2. `Stations/<Name>/CLAUDE.md`

The station's operating instructions — loaded on top of the vault-root `CLAUDE.md` at launch. Author it, do not template it; the mandate drives the content. Follow the vault's documentation conventions (CLAUDE.md § Documentation conventions) but as a session-instruction doc the shape is:

- **H1** `# Station: <Name>`.
- **Intro paragraph** — what the desk is, who does what (e.g. for a read station: the human navigates, Claude reads and judges). State that this file loads on top of the vault-root `CLAUDE.md`, the vault rules still apply (truthful reporting, safety, the precedence order), and where this file is silent the root governs.
- **`## What this station does`** — turn the mandate into input → process → output. Name where Claude's value is (judgment, structure) vs. where the tools' value is (acquisition).
- **`## How <the workflow> works`** — the concrete per-unit loop using the station's actual MCP tools.
- **`## Guardrails`** — any safety/ToS/scope rules. For read-only or external-service stations these are load-bearing; write them as rules a casual override doesn't clear (CLAUDE.md tier-3 precedence). For an **action** station (one where Claude clicks/types/navigates — e.g. a Playwright desk), the guardrails bound *what it may drive*, not *whether it may*: scope the allowed surface (which domains/sites, which actions, what's off-limits such as authenticated sites or destructive operations) rather than imposing the read-station "operator navigates, Claude reads" discipline, which does not apply. If the mandate has no real risk surface, say so plainly instead of inventing ceremony.
- **`## Output`** — the deliverable's exact shape.
- **`## Setup prerequisite`** — anything that must exist before the tools work, plus the launch command (see [Print the launch command](#print-the-launch-command)).

## Wire the Stations convention (idempotent)

The first station already added all of this; **add only what's missing** — check each, then patch. Use `Edit` on `CLAUDE.md` / `.cos-manifest.yml` / `.gitignore`, never `Write` (the rest of each file must survive byte-for-byte).

1. **Folder-map row in `CLAUDE.md`** § Vault folder layout — a `Stations/` row describing the convention (definition + the `--strict-mcp-config` launch mechanic + a pointer to `Stations/README.md`). If present, leave it.
2. **`.cos-manifest.yml`** — `stations: Stations` under `folders:`. If present, leave it.
3. **`.gitignore`** — the two patterns:
   ```
   Stations/*/.env
   Stations/*/mcp.local.json
   ```
   Add under a `# Station secrets` comment if absent.
4. **`Stations/README.md`** — the convention doc (what a station is, the per-station file table, the launch mechanic, a Reference list). If it exists, append a one-line entry for the new station under its Reference list rather than rewriting it.

Each of these is a no-op on the second-and-later station. Confirm by reading the target before editing; don't blindly append a duplicate.

## Print the launch command

The deliverable closes with the exact command, using the **absolute** station path (quote it — station names contain spaces):

```sh
cd "/mnt/d/cos/<vault>/Stations/<Name>" && \
  claude --mcp-config ./mcp.json --strict-mcp-config
```

Add `--dangerously-skip-permissions` only when launching as an unattended tmux sub-session per the vault `CLAUDE.md` (the Lead Research dogfood ran with it). Tell the user `--strict-mcp-config` is what guarantees the session sees **only** this file's servers — without it, the vault-root and global MCP configs would merge in.

## Launching the station (referenced, not duplicated)

The core deliverable is the scaffold. If the user wants the station run now, that is a sub-session launch governed by vault `CLAUDE.md` § Launching a sub-session via tmux — **write the `Sessions/<YYYY-MM-DD <Name> …>.md` record first, then launch**. Do not reproduce the tmux protocol here; defer to that section and to `Stations/README.md`.

**Project-dir gotcha (capturing the conversation ID).** Claude Code keys `~/.claude/projects/` by the session's **actual cwd**, not the git root — a station launched from `Stations/Lead Research/` lands under `-mnt-d-cos-cos-office-Stations-Lead-Research`, not the vault-root project dir. To capture a station sub-session's conversation ID, match that cwd-derived path, not just the newest `.jsonl` mtime under the root project.

## The browser-station pattern (optional)

Apply **only** when the mandate is browsing / reading web pages through a browser MCP (e.g. `chrome-devtools-mcp`). Do not hardcode it into every station.

- **Browser must exist where the MCP runs.** In WSL: `google-chrome-stable` (WSLg renders the window). Verified to launch **headed without `--no-sandbox`** in the Lead Research dogfood.
- **Persistent profile.** Pass `--userDataDir=${HOME}/.cache/chrome-devtools-mcp/<station-slug>` so logins persist across restarts. For a read-focused surface, trim tool categories: `--no-category-performance --no-category-network --no-category-emulation`.
- **Bootstrap deadlock + fix (must carry into any read-station guardrails).** A browser MCP only spawns the browser on the *first tool call*, but an "operator navigates, Claude reads" guardrail bars every navigation to the target site — so no window can ever open and the rule blocks its own setup. **Fix:** permit a one-time `new_page` to `about:blank` purely to spawn the window; the operator then drives it to the target and signs in (the persistent profile makes this one-time). Write this as an explicit `## Guardrails` exception, not a verbal aside — it was a real dead-end found and fixed during the first dogfood.
- **ToS guardrail style for read-only browser stations.** Operator navigates, Claude reads; human pace, low volume; no auto-crawl / no pagination loops; the operator's own authenticated session only — no fake accounts; no third-party scraper-resale APIs as a substitute. State that these are not optional and that a request crossing from "read the page I opened" into "go fetch N pages" must be surfaced, not complied with.

## Finalize

1. **Sanity-check before committing:**
   - `Stations/<Name>/CLAUDE.md` and `Stations/<Name>/mcp.json` exist; `mcp.json` parses as JSON and contains only the intended servers.
   - Any `${VAR}` in `mcp.json` is matched by a documented `.env` var (or a committed `mcp.example.json` if that path was used).
   - The four convention surfaces (folder-map row, manifest line, gitignore patterns, README) are present — added if they were missing, untouched if already there.
2. **Stage specific paths and commit.** Never `git add -A` / `.` — the vault may have unrelated in-flight files. Stage the station folder plus exactly the convention files you actually changed:
   ```sh
   git add "Stations/<Name>/" CLAUDE.md .cos-manifest.yml .gitignore "Stations/README.md"
   git commit -m "stations: add <Name> station"
   ```
   Drop from the `git add` any convention file that was already correct and thus unedited. Quote paths with spaces. Follow any commit-message trailer convention the vault `CLAUDE.md` sets.
3. **Do not push.** Vault push cadence is governed elsewhere; this skill ends at the local commit.
4. **Report:** station name, the MCP server(s) scoped, paths created and modified, which convention surfaces were added vs. already present, the commit hash, and the launch command.

## What this skill does not do

- **No launching by default.** The scaffold is the deliverable; running the station is a separate, orchestrator-governed sub-session launch.
- **No `bootstrap.sh` run.** Stations are not wired into `.claude/` — they're launched explicitly with `--mcp-config`, which is the whole point. `bootstrap.sh` wires `Agents/` and `Skills/`, not `Stations/`.
- **No secret values committed.** `${VAR}`+`.env` or `mcp.example.json`; never a real key in `mcp.json`.
- **No remote git ops** — no push, no PR.
- **No repo registration** — a station is not a sibling repo; that's `cos-add-repo`.

## Failure modes to handle

- **Cwd is not a CoS vault** (no root `CLAUDE.md`) — surface and stop; point at `cos-init` / `cos-onboard`.
- **Station name collides** with an existing `Stations/*/` folder or another vault note title — re-prompt for a unique name; don't overwrite.
- **MCP server config underspecified** — if the user can't supply a concrete server (command/args or URL), don't guess a package; surface what's needed and stop short of committing a config that won't launch.
- **Secret can't be an env var** — fall back to the committed `mcp.example.json` + gitignored real config path; tell the user what to fill in.
- **A convention surface is missing** (first station, or a precursor vault) — create it per the shapes above and say so in the report, rather than assuming it exists.
