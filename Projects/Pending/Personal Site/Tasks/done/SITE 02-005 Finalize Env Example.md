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

## Findings

- The code reads exactly two env vars (`grep process.env.* payload.config.ts app collections`): `DATABASE_URL` and `PAYLOAD_SECRET`. No additional Payload env surfaced — no `serverURL`/preview secret is configured at this stage, so none was added. The "No email adapter" warning is informational (Payload logs email to console) and needs no env.
- The 01-004 placeholders were already shape-correct; this task tightened the comments rather than fixing wrong values: `DATABASE_URL` now explicitly states it matches `docker-compose.yml` (verified: compose `POSTGRES_USER=user` / `POSTGRES_PASSWORD=password` / `POSTGRES_DB=jangwonlee`, port `5432` ↔ `postgres://user:password@localhost:5432/jangwonlee`), `PAYLOAD_SECRET` got a generation hint (`openssl rand -hex 32`), and the stale "nothing here is functional yet" header was corrected (sub-plan 02 vars are now live).
- Tracking confirmed: `git check-ignore .env.example` exits 1 (tracked); `git check-ignore .env` matches (ignored). The `!.env.example` negation from 01-004 still holds. Stripe (sub-plan 05) rows left intact.
- Docs-only commit (no `.ts`/source touched); `npm run lint` clean. Build unaffected — `.env.example` is not compiled and source is unchanged since 02-004's green build.

## Learnings

- Keep `.env.example` to vars the code actually reads — a quick `grep -roE 'process\.env\.[A-Z_]+'` over `payload.config.ts`/`app`/`collections` is the source of truth and prevents documenting env the app never consumes.
