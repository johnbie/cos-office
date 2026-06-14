---
type: plan
tags: [personal-site, blog, payload, lexical, sub-plan]
created: 2026-06-14
created-at: 2026-06-14T12:36:00-07:00
status: pending
parent: "[[Personal Site]]"
depends-on: "[[04 Layout and Home]]"
affects: [Personal Site]
estimate-hours: 6-10
---

# 05 Blog

Build the blog: a Payload `Posts` collection with rich-text authoring, and the public-facing index + post pages that render it. The first real content feature — proves the Payload → Next render path end-to-end.

## What this sub-plan delivers

A single PR:

- **`Posts` collection** in Payload — title, slug, Lexical rich-text body, excerpt, cover image, published date, draft/publish status, optional tags.
- **Blog index** at `/blog` — lists published posts (newest first), with excerpts; respects draft status (drafts never show publicly).
- **Post pages** at `/blog/[slug]` — render the Lexical body to HTML/React with the site typography, cover image, date, tags.
- **Draft preview** — authenticated preview of unpublished posts (Payload preview), so John can review before publish.
- **RSS feed** + **sitemap** covering published posts.
- Clean, stable slugs (slug field validated/unique).

## What this sub-plan does NOT do

- **No landing-page blocks** — that is `06`; the blog body is a single rich-text field, not the composable block system.
- **No comments, no search** (can be later, separate PRs).
- **No commerce, no gated posts.**

## How the session proceeds

1. Pre-flight: fresh `origin/main`; branch `YYYY-MM-DD-blog`.
2. Define the `Posts` collection (fields, Lexical body, draft/publish, slug uniqueness).
3. Build `/blog` index + `/blog/[slug]` pages; wire the Lexical renderer with site typography.
4. Add draft preview (authenticated), RSS, sitemap.
5. Seed a sample post; verify draft hidden / published visible; verify RSS + sitemap.
6. `next build` green; commit, push, open PR with rendered post + index screenshots.

## Acceptance criteria

- PR on `YYYY-MM-DD-blog`; CI green.
- `Posts` collection with Lexical body + draft/publish + unique slugs.
- `/blog` lists only published posts; `/blog/[slug]` renders the body with site styling.
- Draft preview works for authenticated users; drafts never appear publicly.
- RSS feed + sitemap include published posts.

## Reference

- [[Main Plan]]
- [[04 Layout and Home]]
- [[06 Landing Pages]]
- Payload CMS — https://payloadcms.com/docs
