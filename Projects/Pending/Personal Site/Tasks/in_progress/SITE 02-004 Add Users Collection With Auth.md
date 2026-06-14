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
