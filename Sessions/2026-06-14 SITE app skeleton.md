---
type: session
tags: [session]
created: 2026-06-14
created-at: 2026-06-14T13:12:00-07:00
status: running
host-repo: jangwonlee
repo-code: SITE
tmux-session: cos-jangwonlee
claude-conversation-id: (none — --dangerously-skip-permissions writes no JSONL)
branch: 2026-06-14-app-skeleton
project: Personal Site
sub-plan: "01"
started: 2026-06-14T13:12:00-07:00
---

# 2026-06-14 SITE app skeleton

Record of one `coder` tmux sub-session launched by the orchestrator. Works the Personal Site queue, sub-plan `01` (App Skeleton), in the `jangwonlee` repo. First real `coder` run for this project and the first exercise of the per-project queue's execution side.

## Goal

Implement sub-plan `01 App Skeleton` as one PR against `johnbie/jangwonlee` (private): the Next.js (App Router) + TypeScript + Tailwind + shadcn/ui skeleton with lint/format and a CI build, on branch `2026-06-14-app-skeleton`. Four queued tasks, one commit each, one shared branch:

- `SITE 01-001 Initialize Next App` — create-next-app baseline (no deps)
- `SITE 01-002 Initialize Shadcn And Placeholder` — deps: 01-001
- `SITE 01-003 Add Lint And Format` — deps: 01-001
- `SITE 01-004 Add CI Workflow And Env Example` — deps: 01-002, 01-003 (final commit)

## Queue

`Projects/Pending/Personal Site/Tasks/{todo,in_progress,done,failed}/` — tasks tagged `repo: SITE`. The coder picks one at a time, `git mv`s todo→in_progress→done, appends Learnings, and reports DONE/FAILED per task. PR opens after all four land.

## Notes / watch-items

- **create-next-app into a non-empty repo root** — the repo already has genesis files (`README.md`, `.gitattributes`, `AGENTS.md`). 01-001 instructs in-place init preserving those tracked files, not scaffolding into a subdirectory. Surfaced by the planner; watch during execution.
- **`git -C` fails in this WSL setup** — coder must use `cd /mnt/d/cos/jangwonlee && git …`.
- **CRLF guard** — genesis `.gitattributes` should keep checkouts LF; 01-004 verifies.
- **One PR.** All four tasks share `2026-06-14-app-skeleton`. `gh pr create --body-file` is the only remote-affecting unilateral step; **do not merge** (user is the decider). Private repo.

## Outcome

(pending)
