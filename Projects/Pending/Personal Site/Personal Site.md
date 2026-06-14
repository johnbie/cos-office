---
type: project
tags: [project, website, payload, nextjs]
created: 2026-06-14
created-at: 2026-06-14 01:09:15-07:00
status: pending
stage: idea
---

# Personal Site

A new, self-hosted personal website built as a single dynamic web app: a home page, several content-managed landing pages with payment flows, a blog, and room for other dynamic features. This profile captures the direction settled on during the initial scoping conversation so a future session — or a sub-session that scaffolds the repo — can start from the same context. Everything here is a starting position and can be revised as the project firms up.

## What this project is

A greenfield site (separate from the existing `third-brain/blogs` Payload app), aligned with the same self-host-everything, own-your-data, schema-in-git philosophy. The defining requirement is that it is **not a static site** — payment flows force a real server (secure secrets, API routes, webhook handling, persistence), so the whole thing is a dynamic web application.

Scope captured so far:

- **Home page** — marketing entry point.
- **Landing pages with payment flows** — multiple, content-managed; checkout/subscription via a payment provider.
- **Blog** — technical writing.
- **Other dynamic features** — open-ended; auth, accounts, gated content anticipated.

## How it's leaning (decisions, all revisable)

**Stack — Next.js + Payload CMS, one app, one deploy.**
- Next.js (App Router) as the application framework — it handles the static-ish marketing pages, the dynamic features, and the payment server-routes that a pure SSG can't.
- Payload CMS (Next.js-native, code-first, Postgres-backed) for content management of the landing pages and blog, so copy/layout changes don't need a redeploy. Payload's **blocks** system is the fit for composable landing pages.
- A static-site generator (Astro / Next + MDX) was considered and ruled out the moment payment flows entered scope — it remains the right call *only* for a pure static blog, which this isn't.

**Why Payload over alternatives** — code-first schema in git, self-hosted with full data ownership, auth built in, and the CMS + app data share the one Postgres we control. Trade-off accepted: it's a developer's CMS (form-based admin, not a Webflow-style visual canvas) and tracks the Payload `beta` line.

**UI — shadcn/ui** (Radix + Tailwind, copy-into-repo components). Native fit for Next.js; Payload's website template already ships shadcn-style UI, so this is low-friction. Used on the frontend, not the admin panel.

**Payments — Stripe (default assumption).** Use hosted Checkout / Payment Element so card data never touches the server (keeps PCI scope light); the **webhook is the source of truth** for fulfillment (verify signatures, idempotent handlers); secrets stay server-side.

**Hosting** — a long-running Node server, so a VPS-style host (Lightsail *Instance* + Docker, matching the Dokploy/Swarm pattern), **not** static hosting and **not** Lightsail *Containers* (stateless, no persistent storage for the DB). Rough sizing: 2 GB RAM comfortable for Next SSR + Payload + Postgres; build in CI.

**LLM-authored content (aspirational, fits the Third Brain AI leanings).** Payload exposes REST / GraphQL / Local APIs, and there's an official `@payloadcms/plugin-mcp` MCP plugin plus community MCP servers and a Payload Claude Code skill. Path: a scoped "agent" Payload user (create-as-draft only) + the MCP plugin, optionally a custom `createLandingPage` tool that assembles the block/Lexical JSON server-side — so an agent drafts pages and a human reviews before publish.

## Agent tooling (MCP + skills)

Settled 2026-06-14. These become the repo's `## Requirements` block (scoped `agents: claude`) when it's scaffolded, so `agent-doctor` can verify the coder is equipped before the first build session. Two distinct consumers: the **coder sub-session** that builds the app (dev-time), and the aspirational **draft-only content agent** that talks to the live Payload instance (runtime).

**MCP servers (dev-time, for the coder):**
- **Stripe MCP** — required. Create test products/prices, inspect events, trigger/replay webhooks while building the checkout + webhook-as-source-of-truth flow (the riskiest part of the build).
- **Payload MCP** (`@payloadcms/plugin-mcp`) — in scope (CMS kept, decided 2026-06-14). Serves both dev-time schema/API work and the runtime draft-only content agent.
- **Context7** (or equivalent docs MCP) — recommended. Payload tracks a `beta` line and Next App Router shifts fast; current docs beat model-cutoff guessing.
- **Playwright / browser MCP** — later, when there's a checkout flow to drive end-to-end.
- **Postgres MCP** — skip unless a real need surfaces; Payload owns the schema and direct DB poking tempts drift.

**Skills:**
- **`security-review`** (built-in) — required. Payment code, webhook signature verification, secret handling, gated content.
- **`verify` + `run`** (built-in) — required. Drive the real checkout/webhook flow, not just unit tests.
- **Stripe-integration skill** — author via `cos-skillsmith` once the pattern firms up (webhook = source of truth, verify signatures, idempotent handlers, secrets server-side). Candidate for the `skills` repo's pending content strands.
- **Payload Claude Code skill** — pull in if the claimed skill is real; verify at scaffold.
- **Next / Payload / shadcn convention skill** — author *after* the stack is locked, from real conventions, not invented up front.

## Open questions / next steps

- ✅ **Domain — `jangwonlee.ca`**, **site name — "Jangwon Lee"** (decided 2026-06-14). Wordmark is the name itself; a tagline carries the scope (e.g. "writing & things I build"). Distinct product brands can be introduced per-product later without renaming the site.
- ✅ **CMS layer — keep Payload** (decided 2026-06-14). Pulls in the Payload MCP + Payload skill tooling above; trade-off (developer's CMS, beta line) accepted for no-redeploy content editing and the agent-authoring path.
- ✅ **Payment — one-off, for specific products** (decided 2026-06-14). Stripe hosted Checkout sessions + a `payment_intent.succeeded`/`checkout.session.completed` webhook for fulfillment; no subscription/billing-portal machinery.
- When ready to build: scaffold the repo beside the vault, give it a `Repos/<repo>/` note + repo code, and it becomes orchestratable by the `coder`.

## Reference

- [[Main Plan]] — the multi-PR build plan (Track A ships the site; Track B adds commerce later); per-PR detail in `Sub-plans/`
- [[cos-office]] — vault root
- [[cos-tools]]
- Payload MCP plugin — https://payloadcms.com/docs/plugins/mcp
- shadcn/ui — https://ui.shadcn.com
- Stripe Checkout — https://stripe.com/docs/payments/checkout
