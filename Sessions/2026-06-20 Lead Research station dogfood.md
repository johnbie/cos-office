---
type: session
tags: [session, station, lead-research, dogfood]
created: 2026-06-20
created-at: 2026-06-20T00:00:00-07:00
status: active
station: Lead Research
tmux: station-lead-research
conversation-id: TBD
---

First run of the `Stations/` pattern: dogfooding the `Lead Research` station before codifying station-creation as a skill. Goal is to prove the launch command and the Chrome DevTools MCP read loop end-to-end, then capture what worked into `cos-new-station`.

## What this session is

A station sub-session launched from `Stations/Lead Research/` with its own scoped MCP (`chrome-devtools` only), per:

```sh
cd "/mnt/d/cos/cos-office/Stations/Lead Research" && \
  claude --mcp-config ./mcp.json --strict-mcp-config --dangerously-skip-permissions
```

Chrome is installed in WSL (google-chrome-stable 149); WSLg renders the window. The MCP uses a persistent per-station profile at `${HOME}/.cache/chrome-devtools-mcp/lead-research` so the LinkedIn login persists across restarts.

## How it's verified

1. Session launches; `chrome-devtools` tools load under `--strict-mcp-config`.
2. First tool call opens a Chrome window (WSLg); operator logs into LinkedIn once.
3. Operator navigates to a profile/search; orchestrator drives `list_pages` → `select_page` → `take_snapshot` and extracts lead fields.
4. Guardrails hold: operator navigates, station reads — no auto-crawl.

## Reference

- [[Lead Research]] — station definition and SOP
- [[Stations]] — the convention
- Vault `CLAUDE.md` § Launching a sub-session via tmux
