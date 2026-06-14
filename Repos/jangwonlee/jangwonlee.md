---
type: repo
tags: [repo, jangwonlee]
created: 2026-06-14
status: active
repo-path: ../jangwonlee
repo-code: SITE
kind: code
language: TypeScript
framework: Next.js (App Router) + Payload CMS
---

# jangwonlee

The private code repo for the **Jangwon Lee** personal website at [jangwonlee.ca](https://jangwonlee.ca) — a self-hosted dynamic web app: marketing home page, blog, content-managed landing pages, and (later) one-off product sales. Greenfield as of 2026-06-14; currently only a genesis commit (README + `.gitattributes` + `AGENTS.md`). The Next.js application lands in the first feature PR. The full multi-PR build plan and product profile live in this vault under `Projects/Pending/Personal Site/` — this note is the per-repo orientation; the plan is the work breakdown.

## What

```
jangwonlee/
├── README.md          # project overview + stack
├── .gitattributes     # LF normalization (CRLF guard for this WSL drive)
└── AGENTS.md          # ## Requirements — agent skills + MCP, checked by agent-doctor
```

No application code yet. Planned shape once built (per the build plan):

- **Next.js (App Router) + TypeScript** — one app, one deploy. The framework for static-ish marketing pages, dynamic features, and the payment server-routes a pure SSG can't do.
- **Payload CMS** (Next-native, Postgres-backed, code-first schema) — content management for the blog (`Posts`) and composable landing pages (`Pages` via a blocks system); owns `/admin`. Chosen for self-hosted data ownership, schema in git, and built-in auth.
- **shadcn/ui** (Radix + Tailwind, copy-into-repo) — frontend components; not the admin panel.
- **Stripe** hosted Checkout (one-off products; webhook = fulfillment source of truth) — Track B, built when a product exists.

**Validation / quality** — CI (GitHub Actions) runs lint + typecheck + `next build` per PR. `security-review` is required for the payment/webhook/gated-content code. No deploy from a session; production cutover is the user's action.

## How

- **Dev flow** — feature branches + PRs off fresh `origin/main`, date-prefixed (`YYYY-MM-DD-<slug>`), one PR per sub-plan. Never commit to `main` from a sub-session (the genesis commit was the one allowed direct-to-`main` seed). Orchestrated by the `cos-office` `coder` sub-session (code `SITE`).
- **Local dev** — Postgres via Docker compose (added in sub-plan 02); `next dev`. Details land as the app is built.
- **Deploy** — Docker image built in CI, run on a Lightsail *instance* (persistent storage for Postgres), TLS at `jangwonlee.ca`. Pipeline + runbook land in sub-plan 03; **deploy path is runbook-driven by the user, not automated from a session** until proven.
- **Integration points** — orchestrated by [[cos-office]]; build plan at `Projects/Pending/Personal Site/`. Aspirational content-authoring agent (sub-plan 10) uses the Payload MCP plugin against this app.

## Reference

- [[cos-office]] — orchestrating vault
- [[Personal Site]] — product profile + decisions
- [[Main Plan]] — multi-PR build plan
- Repo — https://github.com/johnbie/jangwonlee (private)
- Payload CMS — https://payloadcms.com/docs
- Next.js App Router — https://nextjs.org/docs/app
- shadcn/ui — https://ui.shadcn.com
- Stripe Checkout — https://stripe.com/docs/payments/checkout
