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

## Open questions / next steps

- Confirm the real project/site name and domain.
- Decide whether the CMS layer is truly needed, or whether plain Next + Stripe + Drizzle/Prisma is leaner (hinges on whether non-developers edit content).
- Confirm payment provider (Stripe assumed) and the product model (one-off vs subscription).
- When ready to build: scaffold the repo beside the vault, give it a `Repos/<repo>/` note + repo code, and it becomes orchestratable by the `coder`.

## Reference

- [[cos-office]] — vault root
- [[cos-tools]]
- Payload MCP plugin — https://payloadcms.com/docs/plugins/mcp
- shadcn/ui — https://ui.shadcn.com
- Stripe Checkout — https://stripe.com/docs/payments/checkout
