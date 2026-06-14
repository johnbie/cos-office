---
type: plan
tags: [personal-site, nextjs, shadcn, ci, sub-plan]
created: 2026-06-14
created-at: 2026-06-14T12:32:00-07:00
status: pending
parent: "[[Personal Site]]"
depends-on: "[[00 Scaffold and Register]]"
affects: [Personal Site]
estimate-hours: 3-5
---

# 01 App Skeleton

Stand up the Next.js application skeleton with the frontend tooling locked in, so every later PR builds on a consistent, lint-clean, CI-verified base. No Payload, no content, no commerce — just an app that boots, lints, and builds green in CI. First PR against the repo (branch off the `main` seeded by `00`).

## What this sub-plan delivers

A single PR:

- **Next.js (App Router) + TypeScript** app initialized at the repo root (`create-next-app` baseline), pinned versions.
- **Tailwind CSS** configured; **shadcn/ui** initialized (Radix + Tailwind, copy-into-repo components, `components.json`). One trivial shadcn component rendered on a placeholder page to prove the pipeline.
- **Lint + format** — ESLint (Next config) + Prettier, with a single `lint` script that CI runs.
- **CI** — a GitHub Actions workflow that installs, lints, type-checks, and `next build`s on push/PR. Green required.
- **`.env.example`** documenting the env vars the app will grow into (none functional yet).
- Confirm the genesis `.gitattributes` produces LF checkouts (no `\r` in shell scripts / configs).

## What this sub-plan does NOT do

- **No Payload, no Postgres, no DB** — that is `02`.
- **No real pages or design** — the home page is a placeholder; `04` builds the real layout + home.
- **No deploy** — `03` adds the Dockerfile + Lightsail pipeline.
- **No content collections, no commerce.**

## How the session proceeds

1. Pre-flight: fresh `origin/main`; branch `YYYY-MM-DD-app-skeleton`.
2. `create-next-app` (TypeScript, App Router, Tailwind), pin versions in `package.json`.
3. `shadcn` init; add one component (e.g. `button`); render it on `/` placeholder.
4. Add ESLint + Prettier config + `lint`/`format` scripts.
5. Add the CI workflow (install → lint → typecheck → build).
6. Verify locally: `npm run lint && npm run build` clean; dev server boots and renders the placeholder.
7. Commit, push, open PR with the build output + a screenshot of the placeholder in the body.

## Acceptance criteria

- PR on `YYYY-MM-DD-app-skeleton`; CI green (lint + typecheck + build).
- `next build` succeeds locally; dev server renders a page using a shadcn component.
- ESLint + Prettier configured; `lint` script passes.
- No CRLF artifacts in tracked text files.
- No Payload / DB / commerce code present.

## Reference

- [[Main Plan]]
- [[00 Scaffold and Register]]
- [[02 Payload and Postgres]]
- shadcn/ui — https://ui.shadcn.com
