---
type: task
repo: SITE
project: Personal Site
sub-plan: 02
status: todo
depends-on: []
---

Wire Payload CMS into the existing Next app using the Next-native integration so Payload owns `/admin` and exposes its Local/REST/GraphQL APIs inside the one app / one deploy model. This is the foundation commit of sub-plan 02 — the Postgres adapter, config file, and collections directory structure all land here so the docker Postgres, migrations, and `Users` collection have a config to attach to. It is expected to be the finickiest step (Payload tracks a `beta` line and the Next-native catch-all route has sharp edges), so isolate it cleanly.

### What

- Payload + the Postgres adapter added to `package.json` at **pinned exact versions** (no `^`/`~`), matching the existing pinning discipline (next 16.2.9, react 19.2.4).
- A `payload.config.ts` at the repo root: the Postgres adapter reading `DATABASE_URL`, `secret` reading `PAYLOAD_SECRET`, a `collections` array (empty or near-empty for now — `Users` lands in 02-004), and the admin config.
- `next.config.ts` wrapped with Payload's `withPayload` integration helper (preserving the existing `NextConfig`).
- The Payload Next-native route surface under `app/` (the admin route group and the API catch-all route Payload's integration requires), so `/admin` and Payload's `/api` endpoints are served by the same app.
- Any required `tsconfig`/import-alias wiring for Payload's generated types (`payload-types.ts` location) — the existing `@/*` → `./*` alias must keep resolving.

### How

1. Pre-flight: branch off fresh `origin/main` as `YYYY-MM-DD-payload-postgres`. **All sub-plan 02 commits land on this one branch (one PR).**
2. **Confirm the current integration API with Context7 docs MCP before writing config** — do not rely on model recall. Payload's Next-native setup (the `withPayload` wrapper, the required `app/(payload)` route group + `app/(payload)/api/[...slug]` catch-all, the adapter package name, and the `payload.config.ts` shape) shifts between releases. Pull the exact package names, the current pinnable versions, and the canonical file layout from Context7, then pin those versions in `package.json`.
3. Add the Postgres adapter pointed at `process.env.DATABASE_URL` and `secret: process.env.PAYLOAD_SECRET`. Do not stand up Postgres or run migrations in this commit (02-002 / 02-003) — the config may reference env that is not yet live; that is fine for this commit's scope.
4. Wrap `next.config.ts` with `withPayload(nextConfig)`, keeping the existing `NextConfig` typing.
5. Scaffold the Payload route surface under `app/` per the current docs. Keep the existing `app/layout.tsx`, `app/page.tsx`, and `app/globals.css` intact — Payload's admin route group should sit alongside the existing frontend routes, not replace them.
6. Verify `npm install` resolves with pinned versions, `npm run typecheck` passes, and `npm run build` is still green (build must not require a live DB connection). `npm run lint` clean.
7. Commit as one atomic commit (Payload integration + adapter + config + route surface).

Gotcha from 01: the genesis `.gitattributes` (`* text=auto`) normalizes to LF — verify no CRLF slips into new `.ts` files with `git ls-files --eol`.

### Acceptance

- Payload core + the Postgres adapter are in `package.json` at pinned exact versions.
- `payload.config.ts` exists at the repo root: Postgres adapter on `DATABASE_URL`, `secret` on `PAYLOAD_SECRET`, a `collections` array, admin config.
- `next.config.ts` is wrapped with `withPayload`, existing `NextConfig` preserved.
- The Payload Next-native route surface exists under `app/` (admin route group + API catch-all) without removing the existing `layout.tsx` / `page.tsx` / `globals.css`.
- `npm run typecheck`, `npm run lint`, and `npm run build` all pass without a live DB.
- No `Users` (or other) content collection modeled yet — that is 02-004.

### Reference

- [[02 Payload and Postgres]]
- [[01 App Skeleton]]
- Payload CMS docs — https://payloadcms.com/docs
- Payload Next.js install — https://payloadcms.com/docs/getting-started/installation
