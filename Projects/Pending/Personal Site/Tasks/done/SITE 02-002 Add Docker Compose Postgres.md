---
type: task
repo: SITE
project: Personal Site
sub-plan: 02
status: todo
depends-on:
  - SITE 02-001 Integrate Payload Postgres Adapter.md
---

Stand up a local Postgres for development via Docker Compose so the Payload adapter has a database to connect to, and document the connection env var. The prod database comes with sub-plan 03 (Deploy Pipeline) — this commit is local-dev only. It depends on 02-001 because the adapter configured there is what consumes `DATABASE_URL`; the compose service and the connection string must match the adapter's expectations.

### What

- A `docker-compose.yml` at the repo root defining a single Postgres service: pinned image tag (e.g. `postgres:16`), a named volume for persistence, mapped port `5432`, and `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` matching the `DATABASE_URL` shape already in `.env.example` (`postgres://user:password@localhost:5432/jangwonlee`).
- A documented way to bring it up/down (a `db:up` / `db:down` npm script or a short README note — pick one and make it the single documented path).
- Confirmation that the Payload adapter (02-001) connects to this Postgres using `DATABASE_URL` from `.env` / `.env.local`.

### How

1. On the same `YYYY-MM-DD-payload-postgres` branch, author `docker-compose.yml` with one Postgres service. Pin the image tag (no `latest`). Use a named volume so data survives restarts. Align the credentials and database name with the existing `.env.example` `DATABASE_URL` so a developer copying `.env.example` → `.env` connects with zero edits.
2. Expose the bring-up path: add a `db:up` (`docker compose up -d`) and `db:down` script to `package.json`, **or** document `docker compose up -d` in the README. Do not scatter it — assign this one documented path here. (The `migrate` scripts belong to 02-003, not this task.)
3. Bring the container up locally and confirm the Payload adapter can reach it (a `payload`/adapter connect, or `psql`/`pg_isready` against the mapped port). Do not run migrations here — that is 02-003.
4. Verify the compose file is valid (`docker compose config`), `npm run build` still green, lint clean.
5. Commit as one atomic commit (compose + the bring-up script/doc).

Note: `.env` / `.env.local` stay gitignored (CNA's `.env*` rule); only `.env.example` is tracked. Do not commit a real `.env`.

### Acceptance

- `docker-compose.yml` exists at the repo root with one Postgres service on a pinned image tag, a named volume, and port `5432` mapped.
- The compose credentials/db name match the `DATABASE_URL` in `.env.example`.
- A single documented bring-up path exists (npm script or README) — not both, not scattered.
- `docker compose config` validates; the adapter connects to the running container locally.
- No migrations run in this commit; no real `.env` committed.

### Reference

- [[02 Payload and Postgres]]
- [[03 Deploy Pipeline]]
- Payload Postgres adapter — https://payloadcms.com/docs/database/postgres

## Findings

- Pinned the image to `postgres:16.10-alpine` (exact tag, not `16`/`latest`) to honor the repo's no-float discipline; `docker compose config` validates and the image pulled cleanly (PostgreSQL 16.10).
- Credentials/db wired to match `.env.example` exactly: `POSTGRES_USER=user`, `POSTGRES_PASSWORD=password`, `POSTGRES_DB=jangwonlee`, port `5432` → `DATABASE_URL=postgres://user:password@localhost:5432/jangwonlee`. Named volume `jangwonlee-pgdata` persists data across restarts. Added a `pg_isready` healthcheck so dependents can wait for readiness.
- Single documented bring-up path = `npm run db:up` / `npm run db:down` (wrapping `docker compose up -d` / `down`), referenced from a new README "Local database" section. Did not also scatter the raw docker command elsewhere.
- Verified host→mapped-port connectivity with the same `pg` driver the Postgres adapter uses: `select version()` over `postgres://user:password@localhost:5432/jangwonlee` returned `PostgreSQL 16.10`. No migrations run in this commit (that's 02-003).
- Local `.env` was created (gitignored — `git check-ignore .env` confirms) by copying `.env.example` and filling a real `PAYLOAD_SECRET` via `crypto.randomBytes(32)`. Not committed.

## Learnings

- Docker Desktop's WSL2 integration must be enabled for `docker`/`docker compose` to resolve in this distro — initially `docker` was a stub that errored ("not found in this WSL 2 distro"). Once the user enabled integration, `docker compose version` → v2.40.3 and bring-up worked. Worth a `cos-doctor`/`repo-doctor` note for future DB-dependent phases.
- The container reports `healthy` via the compose healthcheck within ~10s; wait on `docker inspect -f '{{.State.Health.Status}}'` rather than a fixed sleep before running migrations (relevant for 02-003).
