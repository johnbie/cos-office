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

## Findings

- `01-001` scaffolded with `--no-eslint`, so this task added the ESLint toolchain from scratch: `eslint`, `eslint-config-next`, `prettier`, `eslint-config-prettier` (all pinned exact, devDeps).
- Next 16 uses **flat config**. `eslint-config-next@16.2.9` ships flat-config arrays via `.`, `./core-web-vitals`, `./typescript` (each typed `Linter.Config[]`). Config: `import next from "eslint-config-next"` spread into the array, with `eslint-config-prettier/flat` appended **last** to disable conflicting stylistic rules. No `.eslintrc` / `FlatCompat` / `@eslint/eslintrc` needed.
- **ESLint 10 incompatibility:** installing the registry-latest `eslint@10.5.0` made `npm run lint` crash with `TypeError: scopeManager.addGlobals is not a function` — eslint 10 removed/changed an eslint-scope API that eslint-config-next's bundled parser still calls. Its peer range says `>=9.0.0` but it is not actually 10-ready. Pinned `eslint@9.39.4` (latest 9.x) → lint clean.
- Prettier config: `.prettierrc.json` (semi, double quotes, trailing-comma all, printWidth 80) + `.prettierignore`. Genesis docs (`AGENTS.md`, `README.md`, `.gitattributes`) are in `.prettierignore` so the formatter never rewrites files owned outside this app.
- Scripts: `lint` = `eslint .` (the single CI gate), `format` = `prettier --write .`.
- `npm run lint` exit 0; `prettier --check .` clean across the tree; `npm run build` green. `prettier --write` reformatted the shadcn/CNA files (`globals.css`, `components/ui/button.tsx`, `lib/utils.ts`) — those edits land in this commit as the formatting baseline.

## Learnings

- Pin ESLint to the major the framework's shareable config was built against, not registry-latest. `eslint-config-next` peer `>=9` is optimistic; eslint 10 currently breaks it. When a shareable config crashes inside its own parser, suspect an eslint-major mismatch first.
- Lint passing ≠ Prettier-clean. After wiring Prettier, run `prettier --write` once to establish a clean baseline (then `--check` in review), or the next person's `format` run produces a noisy diff. CI here gates on `lint` + `build`, not `prettier --check`, so the formatting baseline must be committed, not assumed.
- Always add genesis/externally-owned docs to `.prettierignore` before the first `--write`, or the formatter will silently rewrite them.
