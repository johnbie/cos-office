---
type: task
repo: SITE
project: Personal Site
sub-plan: 02
status: todo
depends-on:
  - SITE 02-004 Add Users Collection With Auth.md
---

Bring `.env.example` in line with the env surface Payload + Postgres actually introduced, so a developer can copy it to `.env` and boot the admin panel with no guesswork. Sub-plan 01 (01-004) seeded placeholder `DATABASE_URL` and `PAYLOAD_SECRET` rows tagged "sub-plan 02"; this task makes them accurate against the real adapter/config and documents any additional Payload env vars that the integration turned out to need. It depends on 02-004 because the full set of env the admin flow requires is only known once the integration, migrations, and `Users` auth have all landed — this task documents the finished surface, so it reformats / corrects the `.env.example` those tasks' code now reads.

### What

- Updated `.env.example`: the `DATABASE_URL` row matches the `docker-compose.yml` credentials/db name from 02-002 exactly; `PAYLOAD_SECRET` documented with guidance to generate a long random value; any further Payload-required env (e.g. a server URL / preview secret) added with a comment naming sub-plan 02.
- Comments accurate to what the code reads — no stale placeholders, no env the app does not consume.
- `.env.example` remains the only tracked env file (the `!.env.example` negation from 01-004 stays; real `.env` stays ignored).

### How

1. On the same `YYYY-MM-DD-payload-postgres` branch, reconcile `.env.example` against the actual `payload.config.ts` and `docker-compose.yml`: every Payload/Postgres var the code reads is present and correctly described; the `DATABASE_URL` connection string matches the compose service so copy → boot works with zero edits.
2. Remove or correct any sub-plan-02 placeholder that no longer matches reality. Leave the sub-plan-05 Stripe rows and other future placeholders untouched — they belong to later phases.
3. Confirm `git check-ignore .env.example` exits non-zero (still tracked) and a real `.env` is still ignored.
4. This is a docs/template-only change — no app code. Confirm `npm run lint` / `npm run build` unaffected.
5. Commit as one atomic commit (`.env.example` finalization). This is the last content commit of the PR before review.

### Acceptance

- `.env.example` documents every Payload/Postgres env var the code actually reads, with accurate comments tagged to sub-plan 02.
- The `DATABASE_URL` example matches the `docker-compose.yml` credentials/db name from 02-002.
- No stale or unused env placeholders for sub-plan 02; future-phase rows (Stripe, etc.) left intact.
- `.env.example` is tracked; real `.env` remains gitignored.
- No app/source code changed in this commit.

### Reference

- [[02 Payload and Postgres]]
- [[01 App Skeleton]]
- Payload config — https://payloadcms.com/docs/configuration/overview
