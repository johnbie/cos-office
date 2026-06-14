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
