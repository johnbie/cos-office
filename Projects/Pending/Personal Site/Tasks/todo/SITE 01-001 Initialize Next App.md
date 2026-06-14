---
type: task
repo: SITE
project: Personal Site
sub-plan: 01
status: todo
depends-on: []
---

Stand up the Next.js application skeleton at the repo root so every later sub-plan builds on a consistent, pinned foundation. This is the first code to land on the repo (the genesis commit only seeded README + `.gitattributes` + `AGENTS.md`). Get the app booting with App Router, TypeScript, and Tailwind before any other tooling is layered on.

### What

A `create-next-app` baseline initialized at the root of `/mnt/d/cos/jangwonlee`:

- Next.js (App Router) + TypeScript app, source in the App Router layout (`app/` directory).
- Tailwind CSS configured (the `create-next-app` Tailwind option, with `globals.css` and config wired).
- All framework dependency versions **pinned** in `package.json` (no `^`/`~` floats on `next`, `react`, `react-dom`, `typescript`, `tailwindcss`).
- A working `dev` and `build` script; the default placeholder page renders.

### How

1. Pre-flight: branch off fresh `origin/main` as `YYYY-MM-DD-app-skeleton`. All sub-plan 01 commits land on this one branch (one PR).
2. Run `create-next-app` with TypeScript + App Router + Tailwind selected, targeting the repo root. The repo already has files (README, `.gitattributes`, `AGENTS.md`) — initialize in place rather than into a new subdirectory; preserve those tracked files.
3. After scaffolding, edit `package.json` to pin exact versions of `next`, `react`, `react-dom`, `typescript`, `tailwindcss` (and the Tailwind/PostCSS toolchain). Lean on Context7 docs MCP rather than model recall for current pinnable versions — Next App Router shifts fast.
4. Verify `npm install`, `npm run build`, and the dev server all work before committing.
5. Commit this as one atomic commit (the create-next-app baseline). Do not add shadcn, ESLint/Prettier, or CI yet — those are separate commits.

This is the starting point for the other 01 tasks; keep it to the framework baseline only.

### Acceptance

- `package.json` exists at the repo root with `next`, `react`, `react-dom`, `typescript`, `tailwindcss` at pinned (exact) versions.
- `app/` directory exists (App Router); TypeScript config (`tsconfig.json`) present.
- Tailwind is configured (config file + `globals.css` with Tailwind directives wired into the root layout).
- `npm run build` succeeds locally.
- Dev server boots and renders the default page.
- README, `.gitattributes`, and `AGENTS.md` from the genesis commit are preserved.

### Reference

- [[01 App Skeleton]]
- [[Main Plan]]
- Next.js App Router — https://nextjs.org/docs/app
