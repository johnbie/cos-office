# Stations

Functional "desks" the vault can spin up as sub-sessions. Where `Repos/<repo>/` defines a code repo and a repo sub-session runs inside it, a **Station** defines a *job to be done* and a station sub-session runs that job. The tools and responsibilities attach to the station — not to whoever (or whichever model) occupies it.

A Station is the functional sibling of a repo session: same launch/seed/monitor/verify lifecycle, tracked in `Sessions/` like any other sub-session. The difference is what scopes it — a repo session is scoped by its repository; a station session is scoped by its mandate and its toolset.

## What a Station is

Each `Stations/<Name>/` folder holds:

| File | Purpose |
|---|---|
| `CLAUDE.md` | The station's persona + SOP: what the job is, the workflow, the guardrails. Loaded as session instructions on launch (cascades with the vault-root `CLAUDE.md`). |
| `mcp.json` | The MCP servers scoped to this station. Committed when it carries no secrets; uses `${VAR}` references when it does. |
| `mcp.example.json` | Template with placeholders, committed, when a server needs a secret that can't be an env var. The real config is gitignored. |
| `.env` *(optional, gitignored)* | Local secret values referenced by `mcp.json` via `${VAR}` expansion. |

The defining trait: **tools are scoped to the station.** A station's MCP servers reach only that station's sessions — not the orchestrator, not other stations, not the vault at large.

## How to launch a Station

Project-scoped `.mcp.json` resolves to the git root, so a per-station config does not auto-load. Wire it explicitly at launch instead, which also keeps station tools out of every other session:

```sh
cd "/mnt/d/cos/cos-office/Stations/<Name>" && \
  claude --mcp-config ./mcp.json --strict-mcp-config
```

`--strict-mcp-config` makes the session use *only* that file's servers — nothing from the vault root, nothing global. Then run the station per § Launching a sub-session via tmux in the vault `CLAUDE.md`, and track it in `Sessions/`.

## Reference

- [[Lead Research]] — first station: build LinkedIn lead lists with Claude as the thinker, Chrome DevTools MCP as the read path.
- [[Playwright Smoke]] — throwaway action-station (Playwright MCP) used to dogfood `cos-new-station`.
- Vault `CLAUDE.md` § Orchestrating other repos, § Launching a sub-session via tmux.
