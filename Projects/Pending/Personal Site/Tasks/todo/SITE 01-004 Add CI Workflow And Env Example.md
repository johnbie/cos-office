---
type: task
repo: SITE
project: Personal Site
sub-plan: 01
status: todo
depends-on:
  - SITE 01-002 Initialize Shadcn And Placeholder.md
  - SITE 01-003 Add Lint And Format.md
---

Add the CI gate that makes "green build" enforceable, document the env surface the app will grow into, and confirm the genesis `.gitattributes` is producing LF checkouts. This closes out sub-plan 01: a GitHub Actions workflow that installs, lints, type-checks, and builds on every push/PR, so every later sub-plan ships against a verified base. This is the final commit of the one PR; opening the PR is the orchestrator/coder's flow step after this lands.

### What

- A GitHub Actions workflow (`.github/workflows/`) that on push and pull_request: installs deps, runs the `lint` script, runs a TypeScript type-check, and runs `next build`. Green required.
- `.env.example` at the repo root documenting the env vars the app will grow into (Payload, Postgres, Stripe, deploy) — none functional yet, placeholders only, with comments noting which phase activates each.
- Confirmation that tracked text files (shell scripts, configs, workflow YAML) check out LF — no `\r` artifacts — per the genesis `.gitattributes` (`* text=auto`, `*.sh eol=lf`).

### How

1. On the same `YYYY-MM-DD-app-skeleton` branch, author the CI workflow. Steps: checkout, setup Node (pin the version), `npm ci`, `npm run lint`, a typecheck step (`tsc --noEmit` or the project's typecheck script), `npm run build`. Trigger on `push` and `pull_request`.
2. Author `.env.example` with commented placeholders for the env the app grows into (DATABASE_URL / Postgres, PAYLOAD_SECRET, Stripe keys, site URL). Mark each with the sub-plan that activates it. Keep it non-functional — no real secrets, no app code reading them yet.
3. Verify LF: confirm no CRLF in tracked text files (e.g. `git ls-files --eol` or grep for `\r` in `*.sh`, `*.yml`, configs). Fix any that slipped in; the genesis `.gitattributes` should already enforce this.
4. Run `npm run lint && npm run build` locally one final time — clean.
5. Commit as one atomic commit (CI workflow + `.env.example`). After this, push the branch and open the PR with the build output and a screenshot of the placeholder page in the body (coder flow step).

This task depends on both `01-002` (shadcn placeholder must exist for the build/screenshot) and `01-003` (the `lint` script CI invokes must exist).

### Acceptance

- A workflow file under `.github/workflows/` runs install + lint + typecheck + `next build` on push and pull_request.
- `npm run build` succeeds locally.
- `.env.example` exists at the repo root documenting the future env vars (placeholders, none functional).
- No CRLF artifacts in tracked text files.
- No Payload / DB / commerce code present.

### Reference

- [[01 App Skeleton]]
- [[02 Payload and Postgres]]
- GitHub Actions for Node — https://docs.github.com/en/actions/automating-builds-and-tests/building-and-testing-nodejs
