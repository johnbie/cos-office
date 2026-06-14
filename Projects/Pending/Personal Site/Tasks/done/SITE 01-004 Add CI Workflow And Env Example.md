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

## Findings

- CI workflow `.github/workflows/ci.yml`: triggers `push` + `pull_request`; job runs checkout → setup-node → `npm ci` → `npm run lint` → `npm run typecheck` → `npm run build`. Node pinned to `20` (`actions/setup-node@v4`, `cache: npm`) to match next 16's `engines.node >=20.9.0` and the pinned `@types/node@20`.
- Added a `typecheck` script (`tsc --noEmit`) so CI has a dedicated type-check step distinct from `next build`. Passes clean.
- `.env.example`: commented, non-functional placeholders for `NEXT_PUBLIC_SITE_URL` (01+), `DATABASE_URL` + `PAYLOAD_SECRET` (02), Stripe keys + webhook secret (05), `NODE_ENV` (deploy) — each tagged with the activating sub-plan. No app code reads them yet.
- **`.gitignore` blocked the template:** CNA's `.env*` rule also ignores `.env.example`. Added a `!.env.example` negation immediately after `.env*` so the template tracks while real `.env`/`.env.local` stay ignored. Confirmed with `git check-ignore .env.example` (exit 1 = not ignored).
- **LF verification:** `git ls-files --eol` reports every tracked text file as `i/lf w/lf` (index AND working tree LF) — zero CRLF. `favicon.ico` is binary (`-text`); SVGs carry no eol info. The genesis `.gitattributes` (`* text=auto`) is doing its job. The per-commit "LF will be replaced by CRLF" warnings are the checkout filter's potential conversion notice, not actual CRLF in the committed blob.
- Final gate green: `npm run lint`, `npm run typecheck`, `npm run build`, `prettier --check .` all clean.

## Learnings

- A `.env*` gitignore rule silently swallows `.env.example`; always add `!.env.example` when introducing the template, and verify with `git check-ignore` rather than assuming `git add` worked.
- `git ls-files --eol` is the authoritative LF check (read the `i/` index column, not the working-tree `w/` rendering). Don't trust git's "LF will be replaced by CRLF" warning as evidence of a CRLF problem — the committed blob is normalized to LF by `* text=auto`; the warning is about the working copy on a Windows/WSL mount.
- Pin the CI Node version to the framework's declared `engines` floor (here `>=20.9` → Node 20), and keep it aligned with `@types/node`, so local types and CI runtime agree.
