# Station: Playwright Smoke

A throwaway station: drive a browser with Playwright MCP to confirm the `Stations/` pattern works for an **action** station — one where Claude clicks, types, and navigates — as opposed to `Lead Research`, which only reads pages a human opened. It exists to dogfood `cos-new-station`; once that's done it gets deleted.

This file loads on top of the vault-root `CLAUDE.md`; the vault rules still apply (truthful reporting, safety, the precedence order). Where this file is silent, the root governs.

## What this station does

Runs a trivial smoke check: open `https://example.com`, confirm the page title and heading, follow the "More information..." link, confirm navigation. Input is nothing; output is a pass/fail report. The point is to exercise Playwright's act path (navigate → assert → click → assert), not to test any real product.

## How the smoke check works

Tool: **Playwright MCP** (`playwright`), the only server in this station's `mcp.json`. Unlike the Chrome DevTools read station, Playwright drives its own browser context — Claude navigates here, by design.

1. `browser_navigate` to `https://example.com`.
2. `browser_snapshot` → assert the title/heading is "Example Domain".
3. `browser_click` the "More information..." link.
4. `browser_snapshot` → assert the URL changed (iana.org).
5. Report pass/fail per step.

## Guardrails

This is an **acting** station, so the read-station discipline (operator navigates, Claude reads; the `about:blank` bootstrap) does **not** apply — Claude drives. The only scope rule:

- **Stay on `example.com` / its linked IANA page.** This is a throwaway smoke test, not a general web automaton. Don't navigate elsewhere, don't submit forms, don't touch authenticated sites.

## Output

A short pass/fail list, one line per step, with the asserted value seen.

## Setup prerequisite

Playwright MCP downloads its own browser on first run. Launch:

```sh
cd "/mnt/d/cos/cos-office/Stations/Playwright Smoke" && \
  claude --mcp-config ./mcp.json --strict-mcp-config
```
