---
type: plan
tags: [personal-site, deploy, docker, lightsail, sub-plan]
created: 2026-06-14
created-at: 2026-06-14T12:34:00-07:00
status: pending
parent: "[[Personal Site]]"
depends-on: "[[02 Payload and Postgres]]"
affects: [Personal Site]
estimate-hours: 4-8
---

# 03 Deploy Pipeline

Land the deploy pipeline early so every PR after this ships to a live URL and VPS/Docker problems surface while the app is still trivial — not in a big-bang at the end. This PR delivers the production **Dockerfile**, host setup, env/secrets handling, domain + TLS, and the prod migration step. The PR lands the *config and code*; the **production cutover is John's explicit action** — no deploy from a session (vault § Development flow).

## What this sub-plan delivers

A single PR plus a documented runbook:

- **Production Dockerfile** — multi-stage build producing a runnable Next + Payload image; build in CI, not on the host.
- **Host setup** — Lightsail **Instance** (not Containers — needs persistent storage for Postgres) running Docker, sized ~2 GB RAM (Next SSR + Payload + Postgres). Compose or equivalent for app + Postgres on the instance.
- **Env/secrets** — server-side secret handling (Payload secret, DB creds); documented, never committed.
- **Domain + TLS** — `jangwonlee.ca` pointed at the instance, TLS (reverse proxy / Caddy / nginx + certbot, chosen in-session).
- **Prod migrations** — a documented, repeatable migration step run on deploy.
- **Deploy runbook** in the PR body: exact steps for John to perform the production cutover and each subsequent deploy.

## What this sub-plan does NOT do

- **Does not perform the production cutover** — that is John's action, following the runbook. The session sets up everything up to (not including) flipping prod live.
- **No CI auto-deploy to prod** unless John opts in — default is build-image-in-CI, deploy-by-runbook. (A later PR can add push-to-deploy once the manual path is proven.)
- **No app features** — purely the deploy substrate.

## How the session proceeds

1. Pre-flight: fresh `origin/main`; branch `YYYY-MM-DD-deploy-pipeline`.
2. Author the production Dockerfile; verify the image builds and runs locally.
3. Author host config (compose for app + Postgres, reverse proxy + TLS).
4. Document env/secrets and the prod migration step.
5. Write the deploy runbook (provision instance → DNS → TLS → first deploy → migrate → verify).
6. Verify the image boots locally against a prod-like config; capture output.
7. Commit, push, open PR with the Dockerfile build output + the full runbook in the body.
8. Surface to John: the cutover runbook for his action.

## Acceptance criteria

- PR on `YYYY-MM-DD-deploy-pipeline`; CI builds the production image green.
- Image runs locally and serves the app + admin against a prod-like Postgres.
- Deploy runbook present in the PR body: provisioning, DNS, TLS, deploy, migrate, verify — reproducible by John.
- Secrets documented and kept out of git.
- No production cutover performed by the session.

## Reference

- [[Main Plan]]
- [[02 Payload and Postgres]]
- [[04 Layout and Home]]
