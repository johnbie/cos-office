---
type: task
repo: SITE
project: Personal Site
sub-plan: 01
status: todo
depends-on:
  - SITE 01-001 Initialize Next App.md
---

Initialize shadcn/ui on top of the Next + Tailwind baseline and render one trivial component on a placeholder page, proving the Radix + Tailwind + copy-into-repo component pipeline works end to end. This de-risks the component layer before `04` builds the real layout and home page.

### What

- shadcn/ui initialized in the repo: `components.json` present, the shadcn alias/import paths wired into `tsconfig.json`/Tailwind config, and the base CSS variables/theme tokens shadcn writes into `globals.css`.
- One shadcn component added by copy-into-repo (e.g. `button`) under the components directory shadcn configures.
- The placeholder home page (`app/page.tsx`) renders that shadcn component so the pipeline is provably working.

### How

1. On the same `YYYY-MM-DD-app-skeleton` branch, run the `shadcn` init against the existing Next + Tailwind app. Use Context7 docs MCP for the current `shadcn` CLI invocation — the CLI and package name have churned.
2. Add one trivial component, e.g. `button`.
3. Edit `app/page.tsx` to render that component (a placeholder page is fine — `04` builds the real home). Keep it minimal; no design work.
4. Verify `npm run build` succeeds and the dev server renders the component.
5. Commit as one atomic commit (shadcn init + placeholder usage).

### Acceptance

- `components.json` exists at the repo root.
- At least one shadcn component (e.g. `button`) exists in the repo's components directory.
- `app/page.tsx` renders the shadcn component; dev server displays it.
- `npm run build` succeeds locally.
- No Payload / DB / commerce code introduced.

### Reference

- [[01 App Skeleton]]
- shadcn/ui — https://ui.shadcn.com

## Findings

- The `shadcn` CLI has churned significantly. `init` now requires `-b/--base <radix|base>` (component library) and a `-p/--preset <nova|vega|maia|lyra|mira|luma|sera|rhea>`; the old `-b <color>` is gone and `init` prompts interactively without a preset. Working non-interactive invocation: `npx shadcn@latest init -b radix -p nova -y -f`, then `npx shadcn@latest add button -y`.
- init detected the existing Next.js app + Tailwind v4 and the `@/*` import alias automatically; wrote `components.json` (style `radix-nova`, baseColor neutral), created `lib/utils.ts`, and injected theme CSS variables + `@import "tw-animate-css"` into `app/globals.css`. No `tailwind.config` needed (v4).
- The CLI added itself (`shadcn`) to **runtime `dependencies`** along with class-variance-authority, clsx, lucide-react, radix-ui, tailwind-merge, tw-animate-css — all with `^` floats. Pinned all to exact resolved versions and **moved `shadcn` to `devDependencies`** (it is a build-time CLI, should not ship to the Docker runtime).
- Button verified rendering in the dev server: HTML contains `<button data-slot="button" ...>shadcn/ui is wired up</button>` with full cva class set; `GET /` → HTTP 200. `npm run build` green (4 static routes).

## Learnings

- **Stale dev servers cause false negatives.** A `next dev` from a prior task survived its `kill`, held port 3000, and the new server silently moved to 3001 — so curling 3000 returned the *old* page (HTTP 200, no errors, wrong content) and looked like a render failure. Fix: `pkill -9 -f next` between runs and pin the port (`PORT=3010 npm run dev`), then check the dev log's `Local:` line for the actual port before curling. Always warm up once (dev compiles on first request) before asserting on HTML.
- shadcn preset/base names are version-volatile — pass them explicitly and be ready to read the CLI's "Available presets:" error to discover valid values rather than guessing.
