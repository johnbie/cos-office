---
type: plan
tags: [personal-site, frontend, shadcn, design, sub-plan]
created: 2026-06-14
created-at: 2026-06-14T12:35:00-07:00
status: pending
parent: "[[Personal Site]]"
depends-on: "[[03 Deploy Pipeline]]"
affects: [Personal Site]
estimate-hours: 4-8
---

# 04 Layout and Home

Build the visible shell of the site — the global layout and the marketing home page — so there is a real front door before content collections land. Establishes the design system (theme tokens, typography, nav, footer) that the blog and landing pages inherit.

## What this sub-plan delivers

A single PR:

- **Global layout** — root layout with header/nav, footer, and a shared container/typography system built on shadcn/ui + Tailwind.
- **Theme tokens** — color, spacing, typography scale; light/dark handling decided in-session (the vault default is dark, but the public site is John's design call).
- **Marketing home page** at `/` — a real, content-bearing landing (hero, brief intro, links to blog/work), replacing the `01` placeholder.
- **Responsive** — works at mobile + desktop breakpoints.
- **Metadata** — title/description/OpenGraph defaults for the site.

## What this sub-plan does NOT do

- **No CMS-driven home content yet** — the home copy can be hardcoded or lightly config-driven; full block-based content is `06`. (If trivial, the home may consume a Payload `globals` entry — session's call, but not required here.)
- **No blog, no landing pages, no products.**

## How the session proceeds

1. Pre-flight: fresh `origin/main`; branch `YYYY-MM-DD-layout-home`.
2. Build the root layout (nav + footer + container), define theme tokens + typography.
3. Build the home page sections (hero + intro + nav to blog/work).
4. Add site metadata/OpenGraph defaults.
5. Verify responsive rendering; `next build` green.
6. Commit, push, open PR with desktop + mobile screenshots.

## Acceptance criteria

- PR on `YYYY-MM-DD-layout-home`; CI green.
- Home page renders a real layout (nav, footer, hero) responsively.
- Theme tokens + typography system in place and reused by the layout.
- Site metadata/OpenGraph defaults set.

## Reference

- [[Main Plan]]
- [[03 Deploy Pipeline]]
- [[05 Blog]]
- shadcn/ui — https://ui.shadcn.com
