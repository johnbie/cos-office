---
type: plan
tags: [personal-site, nextjs, payload, stripe, plan, main-plan]
created: 2026-06-14
created-at: 2026-06-14T12:30:00-07:00
status: pending
affects: [Personal Site]
estimate-days: open-ended
---

# Main Plan

Build [[Personal Site]] — a self-hosted dynamic web app at `jangwonlee.ca` (site name "Jangwon Lee"): a marketing home page, a blog, content-managed landing pages, and — later — one-off product sales. The stack is settled (Next.js App Router + Payload CMS + shadcn/ui, one app/one deploy, Postgres, Lightsail-instance Docker host); the open work is sequencing the build into reviewable, shippable units. This plan slices the work into two tracks. **Track A** ships a complete, live content site with zero commerce code. **Track B** adds monetization the day there's an actual product to sell — built last, on purpose, because commerce is dead weight until then.

Each sub-plan below is **one PR** = **one `coder` sub-session** (one full flow: branch off fresh `origin/main`, implement, verify, PR, report). The exception is `00`, which has no PR — it creates and registers the repo. Track B sub-plans are deliberately under-specified (`status: deferred`); they get fleshed out when activated, against the real product and the payment decisions made then.

## What the build must deliver

- A live site at `jangwonlee.ca` with TLS, deployed from a Docker image on a Lightsail instance, Postgres-backed.
- Content (home, landing pages, blog posts) editable through the Payload admin without a redeploy.
- A blog with draft/publish, clean post URLs, RSS, and a sitemap.
- Composable landing pages built from Payload blocks, with draft preview.
- **(Track B, later)** One-off product purchase via Stripe hosted Checkout, with a signed, idempotent webhook as the fulfillment source of truth, and purchased-content gating behind auth.
- No correctness or security regressions in the payment path — signature verification, idempotency, server-side secrets, light PCI scope (card data never touches our server).

## How the work is sliced

**Phase 0 — Register**
- **[[00 Scaffold and Register]]** — no PR. Create the repo + private GitHub remote, seed `main` with a minimal genesis (README + `.gitattributes`), register it in the vault via `cos-add-repo` (repo code **`SITE`**), wire `coder` via `bootstrap.sh`, drop the tooling block into the new repo's `AGENTS.md` `## Requirements`. Precondition for every PR below.

**Track A — Ship the personal site (now)**
- **[[01 App Skeleton]]** — Next.js App Router + TypeScript + Tailwind + shadcn/ui + lint/format + CI build. Boots, lints, builds green in CI.
- **[[02 Payload and Postgres]]** — integrate Payload CMS, Postgres (local Docker compose), admin panel, migrations, `Users` collection. Admin loads, DB migrates clean.
- **[[03 Deploy Pipeline]]** — production Dockerfile, Lightsail instance, env/secrets, `jangwonlee.ca` + TLS, prod migration step. Code + config land via PR; **production cutover is John's call** — no deploy from a session.
- **[[04 Layout and Home]]** — global nav, footer, typography, theme tokens, marketing home page.
- **[[05 Blog]]** — `Posts` collection (Lexical), draft/publish, index + slug pages, RSS + sitemap.
- **[[06 Landing Pages]]** — Payload blocks (hero/content/CTA), `Pages` collection, render pipeline, draft preview.

**Track B — Monetization (when a product exists; deferred)**
- **[[07 Products and Checkout]]** — `Products` collection, Stripe product/price sync, hosted Checkout, success/cancel pages.
- **[[08 Webhook and Fulfillment]]** — signed, idempotent Stripe webhook; `Orders`/entitlements. *security-review.*
- **[[09 Auth and Gated Content]]** — Payload frontend auth, accounts, gate purchased content against `08` entitlements.

**Independent enhancer (anytime after `06`)**
- **[[10 LLM Draft-Content Agent]]** — Payload MCP + scoped draft-only Payload user + optional `createLandingPage` tool. Serves content authoring, not commerce — not gated behind Track B.

## What concerns shape the work

- **Deploy early, on purpose.** `03` lands right after the foundation so every later PR ships to a live URL and VPS/Docker problems surface while the app is trivial — not in a big-bang at the end.
- **CRLF will bite.** This is a Windows/WSL drive; we've hit `bash\r` and mangled-frontmatter failures before. `01` ships `.gitattributes` (`* text=auto`, `*.sh eol=lf`) in the genesis so checkouts are LF from day one.
- **Payload tracks a `beta` line; Next App Router shifts fast.** Pin versions, and lean on the Context7 docs MCP rather than model-cutoff recall for both. Expect the admin integration in `02` to be the finickiest foundation step — isolated in its own PR for that reason.
- **The commerce pair (`07`/`08`) is the only security-sensitive code.** Both get a `security-review` pass. The webhook — not the client redirect — is the fulfillment source of truth: verify signatures, make handlers idempotent, keep secrets server-side.
- **Track B is under-specified by design.** Writing exhaustive commerce specs now would be speculative — the product model (one-off, specific products) is set, but the actual products, prices, and gating rules aren't. Flesh `07`–`09` out when a product exists.

## How it ships

Per the vault's § Development flow:

- `00` does no sibling PR — it seeds `main` (genesis commit) and registers the repo. Genesis-on-`main` is the one allowed direct-to-`main` write (a repo needs a base branch before any feature branch).
- Every Track A/B sub-plan branches off fresh `origin/main`, date-prefixed (`YYYY-MM-DD-<slug>`), opens a PR with full command logs, and surfaces the PR URL back to the orchestrator.
- **No deploy from inside any session.** `03` lands deploy *config*; the production cutover is John's explicit action.
- PR merges are John's call (the decider); the orchestrator operates the sub-session lifecycle and verifies outcomes.

## Verification (orchestrator)

- `00`: repo exists with remote, `main` has the genesis, `Repos/Personal Site/` note + `SITE` code exist, `bootstrap.sh` wired `coder` into the new repo's `.claude/`, `agent-doctor` reports EQUIPPED against the new `## Requirements`.
- Each Track A PR: the sub-session shows the app booting and the relevant feature working (build output, admin screenshot, rendered page) in the PR body.
- `03` onward: each later PR's preview/prod URL renders.
- `08`: PR body shows a Stripe test event triggered + replayed (idempotency proven) via the Stripe MCP, with signature verification exercised.

## Reference

- [[Personal Site]]
- [[cos-office]]
- [[cos-tools]]
- Payload CMS — https://payloadcms.com/docs
- Payload MCP plugin — https://payloadcms.com/docs/plugins/mcp
- shadcn/ui — https://ui.shadcn.com
- Stripe Checkout — https://stripe.com/docs/payments/checkout
