---
type: session
tags: [session, station, lead-research, dogfood]
created: 2026-06-20
created-at: 2026-06-20T00:00:00-07:00
status: verified
station: Lead Research
tmux: station-lead-research
conversation-id: bfd4f668-215e-4dff-acc8-ae9eb13c9cf4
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

## Findings

Verified end-to-end on first run (conv `bfd4f668`):

- **Launch works.** `claude --mcp-config ./mcp.json --strict-mcp-config` loads only `chrome-devtools`; no leakage from vault root. Confirmed by asking the session to list its tools.
- **Chrome/WSLg works.** `google-chrome-stable` 149 launches headed under WSLg **without `--no-sandbox`**; persistent profile at `${HOME}/.cache/chrome-devtools-mcp/lead-research` keeps the LinkedIn login across restarts.
- **Read loop works.** `list_pages → select_page → take_snapshot` read the live LinkedIn feed; the station extracted structured content and correctly judged it not a lead candidate (home feed), then waited for the operator to navigate.
- **Guardrails hold.** The station *refused* the orchestrator's instruction to `new_page` to LinkedIn, treating it as a safety-bearing rule a casual override doesn't clear. Correct behavior.
- **Bug found + fixed: bootstrap deadlock.** The "operator navigates, Claude reads" rule blocked its own setup — the MCP only spawns Chrome on a tool call, but every LinkedIn `new_page` is barred, so no window could open. Fix: allow a one-time `new_page` to `about:blank` to spawn the window. Folded into [[Lead Research]] § guardrails + read loop. This must carry into the `cos-new-station` skill.
- **Project-dir note.** Claude Code keys its `~/.claude/projects/` folder by the session's actual cwd (`-mnt-d-cos-cos-office-Stations-Lead-Research`), not the git root — so finding a sub-session's conversation ID means matching the cwd path, not just newest mtime under the root project.

Next: author `cos-new-station` via `cos-skillsmith`, dogfood it by creating station #2, tune, then ship the convention to `cos-tools` via `cos-ship-to-toolkit`.

## Reference

- [[Lead Research]] — station definition and SOP
- [[Stations]] — the convention
- Vault `CLAUDE.md` § Launching a sub-session via tmux
