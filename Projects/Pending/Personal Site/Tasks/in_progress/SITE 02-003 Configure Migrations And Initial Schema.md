---
type: task
repo: SITE
project: Personal Site
sub-plan: 02
status: todo
depends-on:
  - SITE 02-001 Integrate Payload Postgres Adapter.md
  - SITE 02-002 Add Docker Compose Postgres.md
---

Wire Payload's migration workflow and generate + apply the initial schema, so the database is reproducible from empty rather than auto-pushed at runtime. This makes the prod deploy in sub-plan 03 deterministic and gives reviewers a `migrate` script to run. It depends on 02-001 (it edits the Payload config / `package.json` that the integration introduced and that defines the migration directory) and on 02-002 (generating and applying a migration needs the local Postgres running).

### What

- Migration configuration in `payload.config.ts` (or the adapter options): a committed migrations directory (e.g. `migrations/`) and, if the current Payload version requires it for production, `push: false` / dev-mode settings per the docs.
- A documented `migrate` workflow exposed as npm scripts: at minimum `migrate:create` (generate) and `migrate` (apply). Assign these migration scripts to **this** task — they are the migration tooling's home.
- An initial migration committed under the migrations directory representing the schema at this point (Payload's base/system tables — `Users` schema lands in 02-004 as a follow-on migration).
- Confirmation the migration applies cleanly against an **empty** database.

### How

1. On the same `YYYY-MM-DD-payload-postgres` branch, configure the migrations directory in the Payload config per current Payload docs (confirm the exact migration commands and config keys via Context7 if they differ from recall — Payload's migration CLI surface has changed across versions).
2. Add `migrate` and `migrate:create` (and any `migrate:status`) scripts to `package.json`. These are the single home for migration commands — do not duplicate them elsewhere.
3. With the local Postgres (02-002) running against an **empty** DB, generate the initial migration and apply it. Commit the generated migration file(s).
4. Verify the round trip: drop/recreate the DB (or use a fresh volume), run `migrate`, and confirm it applies clean from empty with no errors. Capture the migration output for the PR body.
5. Confirm `npm run typecheck`, `npm run lint`, `npm run build` still green.
6. Commit as one atomic commit (migration config + scripts + initial migration files).

Gotcha: keep generated migration files LF (`git ls-files --eol`); Payload's generator may emit platform line endings on this WSL mount.

### Acceptance

- The Payload config defines a committed migrations directory.
- `package.json` has documented `migrate` and `migrate:create` scripts (the migration tooling's single home).
- An initial migration is committed and applies cleanly against an empty Postgres.
- Re-running migrate from an empty DB succeeds with no errors (verified locally).
- `npm run typecheck`, `npm run lint`, `npm run build` pass.

### Reference

- [[02 Payload and Postgres]]
- [[03 Deploy Pipeline]]
- Payload migrations — https://payloadcms.com/docs/database/migrations
