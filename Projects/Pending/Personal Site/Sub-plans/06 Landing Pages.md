---
type: plan
tags: [personal-site, payload, blocks, landing-pages, sub-plan]
created: 2026-06-14
created-at: 2026-06-14T12:37:00-07:00
status: pending
parent: "[[Personal Site]]"
depends-on: "[[05 Blog]]"
affects: [Personal Site]
estimate-hours: 6-10
---

# 06 Landing Pages

Build the composable landing-page engine: a Payload `Pages` collection driven by a **blocks** system, with a render pipeline that maps each block type to a React component. This is the content-managed surface marketing pages (and, later, product pages) sit on — copy/layout editable in the admin without a redeploy. Completes Track A: after this, the site is a full content-managed personal site.

## What this sub-plan delivers

A single PR:

- **`Pages` collection** — title, slug, SEO/meta, and a `layout` blocks field; draft/publish + draft preview (mirroring `05`).
- **Block set** (initial) — Hero, Rich-text/Content, Call-to-action, Media/Image, and a simple Feature/columns block. Each block is a Payload block definition + a matching React renderer.
- **Render pipeline** — `/[slug]` (or a `/p/[slug]` namespace, decided in-session to avoid colliding with reserved routes) iterates the page's blocks and renders each via a block→component map.
- **Reserved-route safety** — slug routing must not shadow `/blog`, `/admin`, or API routes; validate or namespace.
- **Draft preview** for unpublished pages.

## What this sub-plan does NOT do

- **No product/pricing/checkout blocks** — a Pricing/Buy block belongs with `07` (Products + Checkout), since it depends on the `Products` collection and Stripe. Track A ships the page engine; commerce blocks come in Track B.
- **No per-page auth/gating** — that is `09`.

## How the session proceeds

1. Pre-flight: fresh `origin/main`; branch `YYYY-MM-DD-landing-pages`.
2. Define the `Pages` collection with the `layout` blocks field + draft/publish.
3. Define the initial block set (Payload definitions) + React renderers; build the block→component map.
4. Build the page route + render pipeline; handle reserved-route collisions.
5. Add draft preview.
6. Seed a sample page using several blocks; verify render + draft preview + no route collision.
7. `next build` green; commit, push, open PR with a rendered multi-block page screenshot.

## Acceptance criteria

- PR on `YYYY-MM-DD-landing-pages`; CI green.
- `Pages` collection with a blocks `layout` field, draft/publish, draft preview.
- Initial block set renders correctly via the block→component map.
- Slug routing does not shadow `/blog`, `/admin`, or API routes.
- A sample multi-block page renders end-to-end from the admin.

## Reference

- [[Main Plan]]
- [[05 Blog]]
- [[07 Products and Checkout]]
- Payload CMS — https://payloadcms.com/docs
