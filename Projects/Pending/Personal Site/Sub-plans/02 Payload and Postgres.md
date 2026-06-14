---
type: plan
tags: [personal-site, payload, postgres, cms, sub-plan]
created: 2026-06-14
created-at: 2026-06-14T12:33:00-07:00
status: pending
parent: "[[Personal Site]]"
depends-on: "[[01 App Skeleton]]"
affects: [Personal Site]
estimate-hours: 4-8
---

# 02 Payload and Postgres

Integrate Payload CMS into the Next app and stand up Postgres, so content collections have a home and the admin panel works. This is expected to be the finickiest foundation step (Payload tracks a `beta` line and the Next-native integration has sharp edges), which is why it is isolated in its own PR. Output: a working admin at `/admin`, a Postgres-backed DB with migrations, and a trivial `Users` collection — no content modeling yet.

## What this sub-plan delivers

A single PR:

- **Payload CMS** integrated Next-native (Payload owns `/admin` and exposes its Local/REST/GraphQL APIs within the one app/one deploy model).
- **Postgres** via a local **Docker compose** for development (the prod DB comes with `03`). Connection via env var, documented in `.env.example`.
- **Migrations** wired — schema generated and applied; a documented `migrate` script.
- **`Users` collection** with Payload auth enabled (admin login). No frontend auth yet — admin only.
- Payload config committed (collections dir structure ready for `Posts`/`Pages`/`Products` to land in later PRs).
- Pinned Payload + adapter versions; Context7 docs MCP used to confirm current integration API.

## What this sub-plan does NOT do

- **No content collections beyond `Users`** — `Posts` is `05`, `Pages` is `06`, `Products` is `07`.
- **No frontend auth / accounts** — that is `09`; this PR's auth is admin-panel only.
- **No prod DB / deploy** — `03` provisions Postgres on the host.
- **No design / public pages.**

## How the session proceeds

1. Pre-flight: fresh `origin/main`; branch `YYYY-MM-DD-payload-postgres`.
2. Add Payload + the Postgres adapter; wire the Next-native integration per current docs (Context7).
3. Add `docker-compose.yml` for local Postgres; document the connection env var.
4. Configure migrations; generate + apply the initial schema.
5. Define the `Users` collection with auth; create a first admin user locally.
6. Verify: `/admin` loads, login works, DB migrates clean from empty, `next build` still green.
7. Commit, push, open PR with admin screenshot + migration output in the body.

## Acceptance criteria

- PR on `YYYY-MM-DD-payload-postgres`; CI green.
- `/admin` loads and admin login works against local Postgres.
- Migrations apply cleanly from an empty DB; `migrate` script documented.
- `Users` collection present with auth; no other content collections.
- `.env.example` documents the DB + Payload secret env vars.

## Reference

- [[Main Plan]]
- [[01 App Skeleton]]
- [[03 Deploy Pipeline]]
- Payload CMS — https://payloadcms.com/docs
