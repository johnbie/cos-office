---
type: task
repo: SITE
project: Personal Site
sub-plan: 01
status: todo
depends-on:
  - SITE 01-001 Initialize Next App.md
---

Lock in lint and format tooling so the codebase stays consistent and CI has a single `lint` gate to run. ESLint (Next config) plus Prettier, exposed through npm scripts, gives every later PR a uniform style and a fast correctness check before build.

### What

- ESLint configured with the Next.js config (the `create-next-app` ESLint setup, extended as needed).
- Prettier configured (config file + ignore file), integrated so it does not fight ESLint.
- npm scripts: a single `lint` script (what CI runs) and a `format` script.
- `lint` passes clean against the current tree (including the shadcn placeholder if `01-002` has already landed; otherwise against the baseline app).

### How

1. On the same `YYYY-MM-DD-app-skeleton` branch, add/confirm the ESLint Next config and add Prettier as a dev dependency (pinned).
2. Add a Prettier config file and ignore file; reconcile with ESLint so they do not conflict (use a Prettier/ESLint integration approach rather than overlapping format rules).
3. Add `lint` and `format` scripts to `package.json`. `lint` is the single command CI invokes.
4. Run `npm run lint` and fix any violations until clean.
5. Commit as one atomic commit (lint + format config + scripts).

Ordering note: this task depends only on `01-001`. If it lands after `01-002`, ensure `lint` also passes over the shadcn component and placeholder page.

### Acceptance

- ESLint config present and using the Next config.
- Prettier config + ignore file present; pinned dev dependency.
- `package.json` has a `lint` script and a `format` script.
- `npm run lint` passes clean.

### Reference

- [[01 App Skeleton]]
- Next.js ESLint — https://nextjs.org/docs/app/api-reference/config/eslint
