---
type: plan
tags: [personal-site, payload, mcp, llm, agent, sub-plan, deferred]
created: 2026-06-14
created-at: 2026-06-14T12:41:00-07:00
status: deferred
parent: "[[Personal Site]]"
depends-on: "[[06 Landing Pages]]"
affects: [Personal Site]
estimate-hours: 4-8
---

# 10 LLM Draft-Content Agent

**Deferred — independent enhancer, build anytime after `06`.** An agent that drafts pages/posts into Payload as **drafts only**; a human reviews and publishes. Serves content authoring, not commerce — so it is *not* gated behind Track B; it only needs the content collections (`05`/`06`) stable.

## What this sub-plan will deliver (sketch)

- **Payload MCP plugin** (`@payloadcms/plugin-mcp`) configured against the app.
- **Scoped draft-only Payload user** — an "agent" user that can create drafts but never publish (least privilege).
- **Optional `createLandingPage` tool** — assembles valid block/Lexical JSON server-side so the agent produces well-formed `Pages`/`Posts` without hand-building the document structure.
- Human-in-the-loop publish: the agent drafts, John reviews in the admin and publishes.

## To resolve when activated

- Whether the MCP plugin alone suffices or the custom assembly tool is worth it.
- Exactly which collections the agent may touch, and the permission scoping.
- Guardrails: draft-only enforced server-side, not just by convention.

## Reference

- [[Main Plan]]
- [[06 Landing Pages]]
- [[Personal Site]]
- Payload MCP plugin — https://payloadcms.com/docs/plugins/mcp
