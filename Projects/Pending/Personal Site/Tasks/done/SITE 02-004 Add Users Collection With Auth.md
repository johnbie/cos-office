---
type: task
repo: SITE
project: Personal Site
sub-plan: 02
status: todo
depends-on:
  - SITE 02-001 Integrate Payload Postgres Adapter.md
  - SITE 02-003 Configure Migrations And Initial Schema.md
---

Define the `Users` collection with Payload auth enabled so the admin panel has real login, and confirm the end-to-end flow: `/admin` loads, an admin user can log in against local Postgres. This is admin-panel auth only — no frontend accounts (that is sub-plan 09) and no other content collections (`Posts` is 05, `Pages` is 06, `Products` is 07). It depends on 02-001 (it adds a collection to the `collections` array that integration introduced) and on 02-003 (the `Users` table is a schema change that must be expressed as a follow-on migration on top of the initial schema).

### What

- A `Users` collection definition (e.g. `collections/Users.ts`) with `auth: true`, registered in `payload.config.ts`'s `collections` array and set as the admin auth collection.
- A follow-on migration capturing the `Users` table, generated with the same `migrate:create` workflow from 02-003 and applied cleanly on top of the initial migration.
- A documented way to create the first admin user locally (Payload's first-user flow at `/admin`, or a documented seed/`payload create-first-user` step) — note the path, do not commit real credentials.
- Verified end-to-end: migrations clean from empty → `/admin` loads → admin login works against local Postgres.

### How

1. On the same `YYYY-MM-DD-payload-postgres` branch, author the `Users` collection in the collections directory with `auth: true`, and register it in `payload.config.ts`. Confirm the current auth-collection config shape via Context7 if it differs from recall.
2. Generate the follow-on migration with `migrate:create` (the script from 02-003) and apply it. Commit the new migration file alongside the prior initial migration — do not edit the initial migration in place.
3. Bring up local Postgres (02-002), run all migrations from empty, start the dev server, and walk the first-admin-user flow at `/admin`. Confirm login succeeds. Capture the admin screenshot for the PR body.
4. Re-verify the full chain from an empty DB: `migrate` applies both migrations clean, `/admin` loads, login works.
5. Confirm `npm run typecheck`, `npm run lint`, `npm run build` green.
6. Commit as one atomic commit (`Users` collection + its migration). After this lands, push the branch and open the PR with the admin screenshot + migration output in the body (coder flow step).

### Acceptance

- A `Users` collection with `auth: true` exists and is registered in `payload.config.ts`; it is the admin auth collection.
- A follow-on migration for the `Users` table is committed and applies cleanly on top of the initial migration (full chain clean from empty).
- `/admin` loads and admin login works against local Postgres.
- The first-admin-user creation path is documented; no real credentials committed.
- No content collections beyond `Users`; no frontend auth.
- `npm run typecheck`, `npm run lint`, `npm run build` pass.

### Reference

- [[02 Payload and Postgres]]
- [[09 Accounts]]
- Payload authentication — https://payloadcms.com/docs/authentication/overview

## Findings

- **Concrete deviation from the plan (no follow-on migration possible).** The task assumed `Users` would be a follow-on migration on top of 02-003's initial. But Payload auto-provisions a *default* `users` auth collection when the config declares no auth collection (`payload/dist/auth/defaultUser.js`). So `migrate:create initial` in 02-003 — run with `collections: []` — already emitted `users` + `users_sessions` tables. Adding the explicit `collections/Users.ts` (slug `users`, `auth: true`, `useAsTitle: email`, no extra fields) is schema-identical to that default, so `migrate:create users` reports **"No schema changes detected"** and creates nothing. Did NOT force a fake diff (e.g. an unneeded field) just to produce a migration file — that would be contrived. The full schema (incl. users) is captured in the committed `20260614_234209_initial` migration and applies clean from empty.
- What the commit delivers that's real: the auth collection is now **explicit and version-controlled** (a home for future fields), and `admin.user` is set explicitly to `Users.slug` rather than relying on Payload's implicit default.
- **First-admin-user path:** raw `POST /api/users` is correctly blocked by access control (403) — Payload's first-user exception is in the admin UI's create-first-user flow, not raw REST. The documented local path: open `/admin` in a browser (it redirects to `create-first-user`) and fill the form. For headless/automated seeding, use the Local API with env loaded: `node --import tsx --env-file=.env <script>` calling `payload.create({ collection: 'users', data: { email, password } })` (overrideAccess defaults true). No real credentials committed.
- **End-to-end verification (local Postgres, full chain from empty):**
  - `docker compose down -v` → `db:up` → `npm run migrate` → `Migrated: 20260614_234209_initial … Done.`
  - `GET /admin` → HTTP 200 (`<title>Dashboard - Payload</title>`); `GET /admin/login` → HTTP 200 (`<title>Login - Payload</title>`).
  - Seeded admin `admin@jangwonlee.local` via Local API (id=1).
  - `POST /api/users/login` → HTTP 200 `"Authentication Passed"`, JWT issued; `GET /api/users/me` (Bearer JWT) → HTTP 200, `admin@jangwonlee.local`.
  - `typecheck`, `lint`, `build` all green.
- **Screenshot caveat:** a literal browser screenshot could not be captured in this environment — the Playwright chromium binary is present but missing system libs (`libnspr4.so`) and installing them needs sudo (unavailable). Equivalent evidence captured instead (HTTP 200 admin shell + login page, login API "Authentication Passed" + JWT, authenticated `/me`). The user/orchestrator can grab a screenshot by opening `http://localhost:3000/admin` in a browser after `npm run db:up && npm run migrate && npm run dev`.

## Learnings

- When a Payload project sets up its first auth collection, expect the `users` tables to appear in the FIRST migration (Payload's default-user injection), not a later one — the "base tables, then Users" split the plan assumed doesn't match Payload's behavior. If a future plan wants Users isolated in its own migration, it can't be done cleanly; model it together with the initial schema.
- The first-admin-user is not creatable via raw REST `POST /api/users` (403 by access control). Use the browser create-first-user flow or the Local API for automation.
