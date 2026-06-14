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

## Findings

- Payload's current stable line is **3.85.1** (`latest` dist-tag). The `beta` dist-tag points at the *old* `3.0.0-beta.135` line — do not pin to `beta`; the 3.x stable line is the right target. Pinned exact: `payload`, `@payloadcms/next`, `@payloadcms/db-postgres`, `@payloadcms/richtext-lexical` all at `3.85.1`, plus `graphql@16.14.2` (peer `^16.8.1`) and `sharp@0.35.1`.
- `@payloadcms/next@3.85.1` peer range for Next is `>=16.2.6 <17.0.0` (among others) — the repo's `next@16.2.9` satisfies it cleanly, no override needed.
- **Two-root-layout requirement**: Payload's `app/(payload)/layout.tsx` renders its own `<html>`/`<body>` via `RootLayout`. The existing `app/layout.tsx` also does. Next allows exactly one root layout *unless* all routes are partitioned into route groups. So the existing frontend (`layout.tsx`, `page.tsx`, `globals.css`, `favicon.ico`) was `git mv`'d into `app/(frontend)/` — content unchanged, history preserved. This is the canonical Payload+Next layout, and it satisfies "keep existing routes intact, sit alongside, don't replace."
- `@payload-config` import alias added to `tsconfig.json` paths → `./payload.config.ts` (the generated route files import `config from "@payload-config"`). The existing `@/*` → `./*` alias is preserved.
- Build emits the route surface as expected: `/admin/[[...segments]]`, `/api/[...slug]`, `/api/graphql`, `/api/graphql-playground`. Build does **not** require a live DB (confirmed — `next build` green with no Postgres running).
- Stale `.next/**/validator.ts` types referenced the pre-move `app/page`/`app/layout` paths and failed typecheck; `rm -rf .next` + rebuild regenerates them correctly. Run build before typecheck after moving route files.

## Learnings

- **Context7 MCP was not available** in this environment (`claude mcp list` shows no Context7 server; `/doctor` warning was accurate). Fell back to the Payload docs + npm registry to verify package names, the current pinnable version, the `withPayload` import path (`@payloadcms/next/withPayload`), and the canonical `app/(payload)` file layout. Flag for the orchestrator: configure Context7 before the next Payload-heavy phase (05/06/07) so the integration API can be confirmed against live docs.
- The Payload Next-native files carry an "AUTOMATICALLY GENERATED … DO NOT MODIFY" header by convention even when hand-authored — kept the header so a future `create-payload-app`-style regen is recognizable. They lint/format clean under the repo's eslint+prettier as written.
- Keep all Payload route files LF: authored via the Write tool, `git ls-files --eol` confirms `i/lf w/lf`. The working-copy CRLF warning from `git add` is cosmetic (`* text=auto` normalizes the committed blob to LF).
