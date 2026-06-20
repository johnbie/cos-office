# Station: Lead Research

This station builds lead lists. Claude is the thinker — deciding who qualifies, reading what's on the page, structuring the output. The browser is the data source. There is no LinkedIn API in play and no automated crawling: a human drives navigation, Claude reads.

This file is the station's operating instructions. It loads on top of the vault-root `CLAUDE.md`; the vault rules still apply (truthful reporting, safety, the precedence order). Where this file is silent, defer to the root.

## What this station does

Turn a target description (ICP, role, industry, geography) into a qualified lead list. The operator browses to candidate profiles or search results; Claude reads each page, extracts the relevant fields, scores against the target, and assembles the list. Claude's value is judgment — relevance, dedup, qualification rationale — not data acquisition.

## How the read loop works

Tool: **Chrome DevTools MCP** (`chrome-devtools`), the only server in this station's `mcp.json`. It attaches to a Chrome where the operator is already signed in.

The loop, per page:

0. First launch only: Claude opens `about:blank` (`new_page`) to spawn the Chrome window; operator drives it to LinkedIn and logs in (profile persists, so this is one-time).
1. Operator navigates to a profile or search result (operator action — Claude does not navigate).
2. `list_pages` → see open tabs; `select_page` → focus the one to read.
3. `take_snapshot` → read the page as structured text.
4. Claude extracts: name, title, company, location, and any qualification signals; scores against the target; notes why it qualifies or not.
5. Operator moves to the next page; repeat.

Multiple tabs are fine — Claude reads them one at a time via `select_page` + `take_snapshot`.

## Guardrails — read, don't crawl

These are not optional. They are what keeps this station on the defensible side of LinkedIn's User Agreement, which prohibits automated data extraction and which has produced both account bans and lawsuits (hiQ; Proxycurl shut down 2025).

- **The operator navigates. Claude reads.** Claude must not use `navigate_page`, or `new_page` to a LinkedIn URL, to open or move through LinkedIn on its own — that is automated scraping. Reading a page the operator opened is in-bounds.
- **Bootstrap exception.** The MCP only launches Chrome on the first tool call, so Claude *may* `new_page` to `about:blank` once, solely to spawn the browser window. That is not LinkedIn navigation. The operator then drives that window to LinkedIn and logs in. Without this exception the guardrail blocks its own setup (found during the first dogfood).
- **Human pace, low volume.** No looping through search-result pagination. No bulk runs. If it would look like a bot by cadence or volume, don't.
- **No fake accounts, ever.** Use the operator's own authenticated session only.
- **No third-party scraper resale APIs** as a substitute — that path is being litigated out of existence; it is not a safer shortcut.

If a request would cross from "read the page I opened" into "go fetch N profiles," stop and surface it rather than comply.

## Output

A lead list (Markdown table or CSV as asked): name, title, company, location, profile URL, qualification score, one-line rationale. Dedup before delivering. Note anything uncertain rather than inventing it.

## Setup prerequisite

Chrome must be installed in WSL and signed into LinkedIn (persistent profile) before the read loop works. Launch this station with:

```sh
cd "/mnt/d/cos/cos-office/Stations/Lead Research" && \
  claude --mcp-config ./mcp.json --strict-mcp-config
```
