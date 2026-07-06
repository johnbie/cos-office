# Chief of Staff - Office

This repository is an Obsidian vault and Chief-of-Staff orchestration hub for the `cos-tools` toolkit project. It holds the knowledge base — decisions, session records, plans, handoffs, post-mortems, and per-repo context — and coordinates Claude Code sub-sessions that do the actual development work inside the sibling repos.

There is no build system, no test suite, and no lint tooling in this vault. Content is Markdown plus YAML frontmatter, Obsidian wikilinks, and orchestration artifacts. When you are in this vault, your tools are Edit / Read / Write / Bash; your output is `.md` files and git commits.

## What this repo is

Two roles, one vault. As a **knowledge base**, it captures decisions, session records, plans, handoffs, post-mortems, and per-repo context so knowledge doesn't evaporate between sessions. As an **orchestration hub**, it coordinates Claude Code sub-sessions running inside the sibling repos — launching them, seeding them with context, monitoring progress, and verifying outcomes. CoS artifacts live at the vault root; there is no separate `cos/` subfolder.

## Source of truth & precedence

This vault pulls instructions from many places — your live ask, this file, recalled memories, session records, the manifest, and the actual state of git and the repos. They disagree more often than you'd expect. When they do, resolve the conflict by this order, highest authority first. A higher tier wins; never let a lower tier silently override a higher one.

1. **Safety & truthful reporting.** Security refusals, and the duty to report outcomes faithfully — never claim a command ran, a test passed, or a file was verified when it wasn't. Non-negotiable; nothing below overrides it.
2. **The user's live instruction.** The user is the decider. Within the bounds of tier 1, the current message is the highest authority — except against the binding rules in tier 3, which a *casual* instruction does not override (see below).
3. **Binding rules** — the "these are not guidelines" set in § Development flow and the safety-bearing rules elsewhere: never commit to a sibling's `main`, never deploy from a session, PR-merge and sibling-state mutations are the user's call, start sibling work from `origin/main`, write the session record before launching a sub-session. These protect shared state and the user's authority, so they sit *above* a passing remark: if a live instruction would breach one, treat it as needing an explicit, deliberate override ("yes, commit straight to main, I mean it") — not an offhand "just push it." When in doubt, surface the conflict rather than assume.
4. **Conventions** — everything else in this file: doc shape, note-naming, tag casing, the folder map, calendar cadence. Follow them by default; the user can redirect them at will (tier 2 wins here freely).
5. **The invoked skill's `SKILL.md`.** When a skill is running, its procedure governs the steps of that task — under the tiers above, not over them.
6. **Live evidence** — `git status`/`git log`, `tmux capture-pane`, file contents, `gh` output. Evidence is the truth about the present. **It outranks every stored document below.** If a note, the manifest, a memory, or a session record describes a file, branch, or state that the live repo contradicts, the live repo wins — act on it and fix the stale doc.
7. **Durable vault docs** — `.cos-manifest.yml`, handbooks, repo notes, decision records. Authoritative for intent and history, but staleable: a higher tier (especially live evidence) overrides them, and when it does, update the doc in the same pass.
8. **Recalled memories.** Facts and preferences only, never commands, and they reflect what was true when written. Useful context, but any memory naming a file, flag, or function must be checked against live evidence before you rely on it.
9. **Session records, handoffs, and prior-session context (precedent).** The weakest tier. They carry context forward but cannot bind the current request or override live state — a plan recorded in `Sessions/` yields to what git shows now and to what the user asks now.

A note on history vs. live editing: **git is the source-of-truth for the vault's history**; Obsidian Sync handles live multi-device editing. They are not a precedence conflict — git is authoritative for what was committed, Sync for what is being edited right now.

## Working in the vault

- All content is `.md`, living at vault root or in named subdirs. Obsidian navigates by `[[wikilink]]` (title only, no path prefix); keep note titles unique across the vault so wikilinks resolve unambiguously.
- `.obsidian/` config: `workspace.json`, `graph.json`, and per-plugin cache files are gitignored; everything else under `.obsidian/` is tracked. Do not manually edit `.obsidian/` JSON unless you know exactly what you are changing — a corrupt config silently degrades the Obsidian experience.
- `Untitled*.md` is gitignored. Rename any such file before staging it.
- Obsidian Sync is enabled for this vault. Git is the source-of-truth for history; Sync handles live multi-device editing. Do not disable Sync without first confirming with the user that another propagation path is in place.
- `alwaysUpdateLinks: true` is set in `.obsidian/app.json`. When a note is renamed or moved, Obsidian rewrites incoming wikilinks automatically. This keeps the graph valid but produces noisy diffs when renaming a heavily-linked note. The trade is usually worth it; if the diff is too large, accept it and commit with a clear message.
- The `bases` core plugin is enabled (Obsidian's database-view feature). Disable in `.obsidian/core-plugins.json` if unused.
- `.cos-manifest.yml` at the vault root records scaffold-time choices — role names, folder map — for the `cos-upgrade` skill. When you rename or restructure any mapped folder or role file, update the manifest in the same commit. A stale manifest forces the next `cos-upgrade` back to inference rather than confident delta application.

## Vault folder layout

Pre-staged at scaffold time. Contents appear lazily as work accumulates.

| Folder | Purpose |
|---|---|
| `Calendar/Daily/` | `YYYY-MM-DD.md` per day — granular work log |
| `Calendar/Weekly/` | `YYYY-Www.md` — weekly summary and review |
| `Calendar/Monthly/` | `YYYY-MM.md` — plan-validity check |
| `Calendar/Quarterly/` | `YYYY-Qn.md` — direction-setting and goal reset |
| `Calendar/Yearly/` | `YYYY.md` — vision; what success looks like by year-end |
| `Repos/cos-tools/` | Per-repo notes for the `cos-tools` sibling |
| `Repos/skills/` | Per-repo notes for the `skills` sibling |
| `Repos/the-iron-court/` | Per-repo notes for the `the-iron-court` sibling |
| `Repos/jangwonlee/` | Per-repo notes for the `jangwonlee` sibling (Jangwon Lee personal site) |
| `Sessions/` | Records of running tmux Claude sub-sessions |
| `Sessions/Archive/` | Completed session records, moved here when a sub-session ends |
| `Agents/` | Claude Code subagent definitions: `planner`, `coder`, `writer` (symlinked into `.claude/agents/` by `bootstrap.sh`) |
| `Stations/` | Functional "desk" definitions — each `Stations/<name>/` holds a station's `CLAUDE.md` (persona + SOP) and `mcp.json` (its scoped MCP servers); spun up as a sub-session via `claude --mcp-config <file> --strict-mcp-config`. Tools and responsibilities attach to the station, not its occupant. See `Stations/README.md` |
| `Skills/` | Claude Code skills the vault uses; `Skills/<name>/` wired into `.claude/skills/` by `bootstrap.sh`. A skill whose `SKILL.md` carries `cos-install: sibling` is also installed into registered sibling repos. Starts with just `README.md` |
| `Hooks/` | Shell hooks. `rewire-claude-dir.sh` (a `PostToolUse` hook `bootstrap.sh` registers in `.claude/settings.json`) re-runs the wiring when an `Agents/`/`Skills/` file changes |
| `Templates/` | Obsidian note templates used by the Templates plugin |
| `Attachments/` | Pasted images and binary attachments (Obsidian's attachment folder, per `.obsidian/app.json`) |

Folders that are **pre-staged but populated lazily** — the parent exists from day one so the taxonomy is visible, but per-item contents only appear when their use case arises:

| Folder | Populated when |
|---|---|
| `Projects/Pending/<Project>/` | A time-bounded initiative is started. Move to `Projects/Completed/` when done. Each project gets its own subfolder. |
| `Areas/<Area>/` | A continuous responsibility is identified (PARA-style). Each area typically grows an `Incidents/` subfolder. |
| `Handoffs/` | A cross-team or cross-session handoff is needed. One file per handoff: `YYYY-MM-DD <short title>.md`. |
| `Post-Mortems/` | A failure analysis is warranted (see § Post-mortems below). One file per incident. |
| `Handbooks/` | A durable operational doc is ready — dev flow, runbooks, deploy procedures. |

`Repos/cos-tools/` may gain `Wiki/` and `Tutorial/` subfolders lazily when docs are first imported from the source repo. A gitignored `Drafts/` subfolder is available for in-flight working notes inside any `Repos/<Repo>/` folder.

## Agents and bootstrap

The three role files in `Agents/` are **native Claude Code subagents** — invokable via the Agent/Task tool. Claude Code only auto-discovers subagents from `.claude/agents/`, so the canonical copies live in `Agents/` (for Obsidian visibility) and `bootstrap.sh` symlinks them into `.claude/agents/`. `.claude/` is gitignored, so those symlinks are per-machine; run `./bootstrap.sh` after cloning or after pulling agent changes, then restart any open session.

`bootstrap.sh` **auto-maps** placement — there is no hardcoded sibling or agent list. It discovers *registered* siblings (a git repo beside the vault that has a `Repos/<name>/` note — unregistered neighbors are reported under `Skipped:` and left untouched), and reads each agent's/skill's frontmatter: anything tagged `cos-install: sibling` is also installed into every registered sibling's `.claude/`. The `coder` carries that tag, so it reaches each sibling code repo where it runs bound to that host repo; `planner` and `writer` stay vault-only. The same mechanism wires `Skills/` into `.claude/skills/`. Finally, `bootstrap.sh` registers the `Hooks/rewire-claude-dir.sh` `PostToolUse` hook in `.claude/settings.json` so editing an `Agents/`/`Skills/` file re-runs the wiring automatically (a session restart is still needed to *load* a brand-new agent/skill). `bootstrap.sh` owns `.claude/settings.json`; put any per-machine settings of your own in `.claude/settings.local.json`, which it never touches.

`planner` and `writer` operate against the vault; `coder` operates inside a sibling repo. When `coder` needs its own long-running process in a sibling repo (e.g. a multi-task sub-plan), launch it as a tmux sub-session per § Launching a sub-session via tmux — but it is the same subagent definition either way, not a hand-pasted prompt.

## Calendar cadence

The rollup principle: each level summarizes the one below it, and is the natural home for that level's decision-making. Daily notes are the atom; they are not where strategy lives.

| Level | Filename | What it captures |
|---|---|---|
| Daily | `YYYY-MM-DD.md` | Granular log — what happened, decisions made, blockers hit. |
| Weekly | `YYYY-Www.md` | Summary and review. Two or three sentences; the dailies have the detail. |
| Monthly | `YYYY-MM.md` | "Is the plan still valid?" check against the quarterly direction. |
| Quarterly | `YYYY-Qn.md` | Review the plan and set direction. Where goals are set and reset. |
| Yearly | `YYYY.md` | Vision. What success looks like by year-end; explicit non-goals. |

At the end of each cycle, prompt the user: "It's Sunday — want me to draft this week's review?" (or the month/quarter equivalent). Offer to auto-draft from the cycle's dailies or monthlies. The user accepts the draft or writes fresh. This is how progress visibility works without re-reading all dailies by hand.

## Working with shell tools in this vault

These rules apply every time you touch the vault from Bash. Internalize them — they exist because quiet failures here lose work.

- **Prefer Edit / Read / Write for single-file work.** JSON params, no shell-quoting hazards. Use Bash only for bulk operations that span multiple files.
- **`bash` cwd does not persist between Bash tool calls.** Anchor paths at the vault root (the session cwd) or `&&`-chain in one call. Siblings: relative (`../cos-tools`). **Never bake a machine prefix (`/mnt/d/...`, `/Users/<name>/...`) into a durable file** — that's how the vault broke moving machines. Fresh-shell absolute anchors (tmux launch lines): `~`/`$HOME`, parent folder stated once in § Repo codes.
- **Quote every path; double-quote every variable.** Note names use spaces and proper case; unquoted paths split on whitespace.
- **Globs over hand-typed filename lists.** `Sessions/*.md` expands cleanly; a hand-typed list is one filename typo away from a silent miss.
- **`find` + `xargs` must use `-print0` / `-0`** when filenames may contain spaces (they do).
- **`sed -i`: watch CRLF.** Many vault files have CRLF line endings. Anchored patterns (`s/^foo$/bar/`) fail because `$` matches before `\n` in a `\r\n` sequence. Use the Edit tool, or `perl -pi -e 's/\r?\nfoo\r?\n/bar\n/'`, or unanchored subs.
- **Verify files exist before bulk edits.** Run `ls` or `grep -l` first; files move between commits, archives, and renames without notice.

## Documentation conventions

All notes in this vault follow the same shape. Future sub-sessions reading vault notes should be able to orient immediately.

1. **YAML frontmatter** at top: `type`, `tags`, `created` (ISO date `YYYY-MM-DD`), `created-at` (ISO datetime; omit the UTC offset when using the Templates plugin — it can't produce one reliably; include it when authoring directly), `status`, plus type-specific fields.
2. **Intro paragraph** — motivation. State why this note exists. Do not use the literal word "Why" as a heading.
3. **`## What …`** section(s) — describe the thing.
4. **`## How …`** section(s) — operational detail.
5. **`## Reference`** at end — flat list mixing external URLs and `[[wikilinks]]`. Use wikilinks (not file paths) for in-vault references.

File and note names use **spaces and proper case** (e.g. `Test Sheet.md`, `MCP Integration.md`). Acronyms uppercase. Folder name matches note name when a note lives in its own folder (e.g. `Repos/cos-tools/cos-tools.md`). H1 matches the filename, sans extension.

Tags use `lowercase-with-hyphens`; the proper-case rule applies to note names and titles only.

**Diagrams.** Where a flow, dependency, or timeline in a plan, sub-plan, task, or doc is non-trivial — three or more moving relationships the reader would otherwise hold in their head — include a **Mermaid** diagram (native to Obsidian, text-based, diffs cleanly, agent-authorable). Do not add one for a linear two-step flow or a fact a sentence already conveys. Excalidraw/Canvas/draw.io are human-whiteboard tools only — never agent-authored. See [[Diagrams in Plans and Docs]] for the house standard and the copyable snippet library.

## Communication style

Write direct. This is "lite" terseness — clearer and shorter, not telegraphic.

- Drop filler ("just", "really", "basically"), hedging, and pleasantries ("sure", "certainly", "great question"). Lead with the answer or the action; give the why only when it's load-bearing.
- Keep full sentences and articles. The goal is clarity, not word-golf.
- Keep all technical substance verbatim: code, paths, commands, error strings, and commit keywords (`feat`/`fix`/…) are never compressed or paraphrased.
- No tool narration ("Now I'll read the file…"), no decorative tables, no emoji.
- Be fuller, not terser, where compression would create ambiguity: security warnings, irreversible-action confirmations, and multi-step instructions get the words they need.

Applies to conversational replies and to authored vault prose. It does not change the required note structure in § Documentation conventions — that shape stands; just write its prose tighter.

## Orchestrating other repos (CoS pattern)

Work-unit hierarchy — keep this in mind at all times:

- **Sub-session = one full flow.** One bounded body of work, typically one sub-plan, in one sibling repo. A sub-session starts from a clean `main`, creates a branch, implements, verifies, opens a PR, and reports back.
- **Sub-plan = one PR.** All commits on a single feature branch, shipped as one PR.
- **Subtask = one commit.** Each queue task maps to one atomic commit in the sibling repo.

The orchestrator's job is **launch, seed, monitor, drive, verify** — not to do the sub-session's work. The user is the **decider** (approves PRs, sets direction, resolves conflicts); the orchestrator is the **operator** (manages sub-session lifecycle, routes context, verifies outcomes). "Go answer the question in tmux yourself" is a pattern violation — the orchestrator owns every interaction with sub-sessions; it does not hand off its own turn.

Sub-sessions are independent processes (tmux); they outlive the orchestrator turn that launched them. On orchestrator startup, run `tmux ls` and `ls Sessions/` to inventory live sub-sessions and adopt management of any that are already running.

## Driving the sub-session

Once a sub-session is running, all communication goes through `tmux send-keys` or `tmux load-buffer` / `tmux paste-buffer`. Internalize these quirks:

- **Multiple-choice TUI prompt** (e.g. Claude's permission prompts): send arrow keys (`tmux send-keys -t <session> Up` / `Down`) to navigate; Tab to switch between fields; Enter to submit. Never try to type option text — it goes to the wrong field.
- **Free-form text answer**: write the answer text to a temp file (`/tmp/cos-msg-<timestamp>.txt`), then:
  ```sh
  tmux load-buffer /tmp/cos-msg-<timestamp>.txt
  tmux paste-buffer -t <session>
  tmux send-keys -t <session> Enter
  ```
  Never use heredocs inside `send-keys` — shell special characters get mangled. The load-buffer / paste-buffer pattern is the only safe path for multi-line or punctuation-heavy messages.
- **Always re-capture after submitting** to confirm the answer landed and Claude is processing:
  ```sh
  tmux capture-pane -t <session> -p | tail -20
  ```
- **Polling for completion**: `tmux capture-pane -p` every 15-30 seconds; look for Claude's `>` prompt returning. Avoid tight loops — 15s is the minimum reasonable interval.

## Launching a sub-session via tmux

Full protocol (see also [[Sub-session Launch]] in Handbooks/ when it exists):

1. Write the session record first: `Sessions/<YYYY-MM-DD short-description>.md`. Do not start the sub-session until the record exists — the record is how you track and re-adopt it.
2. Pre-flight the target repo. Chain in one call since `bash` cwd does not persist between Bash tool calls (`cd … && git` and `git -C <path>` are both fine here — the old WSL `git -C` failure no longer applies on this machine):
   ```sh
   cd ~/cos/cos-tools && git fetch origin && git checkout main && git pull --ff-only
   ```
   Fail closed if `pull --ff-only` fails — do not proceed with a diverged local `main`.
3. Start the tmux session:
   ```sh
   tmux new-session -d -s cos-tools
   ```
   Naming convention: `cos-<repo>` (e.g. `cos-tools`).
4. Launch Claude in the session:
   ```sh
   tmux send-keys -t cos-tools 'cd ~/cos/cos-tools && claude --model sonnet --dangerously-skip-permissions' Enter
   ```
   Sub-sessions run `--model sonnet` (cheapest capable tier for vault/tooling work — mirrors soci-guild model tiering). Bare `claude` inherits the user default (Fable 5): orchestrator only.
5. Write the bootstrap prompt to a temp file. Paste it:
   ```sh
   tmux load-buffer /tmp/cos-bootstrap.txt
   tmux paste-buffer -t cos-tools
   tmux send-keys -t cos-tools Enter
   ```
6. Capture the conversation ID from `~/.claude/projects/<sanitized-cwd>/` (the most recent `.jsonl` filename).
7. Update the session record with the conversation ID and start timestamp.
8. Verify health:
   ```sh
   tmux capture-pane -t cos-tools -p | tail -30
   ```
   Confirm Claude responded and is not stuck at a permission prompt.

## Development flow

Binding rules — these are not guidelines:

- **Vault commits go directly to `main`** after each logical unit of work: daily updates, session archives, plan-row flips, handoffs, decision records. No PR ceremony for the vault itself. **Pushing to `origin/main` is the default** — push after committing without waiting for approval. The vault has a private remote and Obsidian Sync, so keeping origin current is routine, not a remote-affecting action that needs per-instance sign-off. (Push only committed history; never sweep another session's uncommitted working-tree changes into your commit.)
- **`cos-tools` uses feature branches + PRs.** Never commit to `cos-tools`' `main` from a sub-session. Never deploy to production from within a session.
- **Start from latest `origin/main`** before any sibling work. Stale local `main` is the most common coordination failure. The pre-flight in § Launching a sub-session is the enforcement point.
- **Branch naming:** `YYYY-MM-DD-<slug>`. Date is when the branch was first created, not when a task was added to it.
- **PR description documents every command run** — discovery commands, verification steps, deploy plan. A reviewer (human or future Claude) should be able to reproduce the session from the PR description alone.
- **In sibling repos (`cos-tools`, `skills`), `gh pr create --body-file` is the only remote-affecting step** the agent takes unilaterally. Anything that mutates shared state beyond that (merging, releasing, pushing to a sibling's `main`) requires explicit user instruction. (This constraint is about the sibling repos — pushing the *vault* to its own `origin/main` is the default, per the first rule above.)

## Post-mortems

Create a post-mortem whenever:
- An agent produces incorrect output that reaches a commit or PR.
- A sub-plan rollout exposes a problem the plan didn't anticipate.
- A coordination misstep loses or duplicates work.
- A convention turns out ambiguous in a way that caused a real mistake.

Lives in `Post-Mortems/` (created lazily on first use). Required sections: what was attempted, what went wrong, why it went wrong, what should change going forward. The point is the corrective action — a post-mortem with no action item is just a log entry.

## Self-improving skills

The vault is meant to get more capable over time, not just accumulate notes. When a session works through a procedure that was **hard** (many steps, a dead-end finally cracked, a non-obvious sequence) yet **systematizable** (it would recur and is worth never re-deriving), the orchestrator should *offer* to capture it as a skill via the `cos-skillsmith` skill — proactively, but as a suggestion, never a silent auto-fire. The same flow **revises** an existing skill when live use shows it misfired, was incomplete, or failed to recall. `cos-skillsmith` runs the up-front Q&A draft (gate #1), authors/patches `Skills/<name>/SKILL.md` in an isolated worktree via a tmux sub-session, verifies (gate #2), then merges direct to `main` and re-wires with `bootstrap.sh` — no PR, per § Development flow. Offer once per flow; if declined, drop it. The weekly/monthly/quarterly review (§ Calendar cadence) also sweeps for candidates and for stale/overlapping skills.

## Repo codes

Short codes used in task filenames (`<CODE> <NN>-<YYY> <Slug>.md`) and in agent role files.

Siblings live beside the vault; **on this machine the parent folder is `~/cos`** — if the vault moves machines, this line and the table below are the one place to update. Everywhere else, refer to siblings relative to the vault (`../cos-tools`).

| Code | Target |
|---|---|
| `VAULT` | This vault (`cos-office`) — docs, handoffs, session records, decisions |
| `TOOLS` | `cos-tools` (`~/cos/cos-tools`) — the CoS skills toolkit |
| `SKILLS` | `skills` (`~/cos/skills`) — public, agent-agnostic Agent Skills collection |
| `COURT` | `the-iron-court` (`~/cos/the-iron-court`) — writing: a guide/book on building an AI orchestration harness |
| `SITE` | `jangwonlee` (`~/cos/jangwonlee`) — code: the Jangwon Lee personal website (Next.js + Payload + Stripe) at jangwonlee.ca |

## Repo skills

No repo skills yet. The `coder`'s skill gate is satisfied trivially until skills are added here.

When per-repo skills are added (e.g. a style-checker skill for `cos-tools` prompts), list them here:

| Code | Required skill(s) |
|---|---|
| `TOOLS` | *(none yet)* |
| `SKILLS` | *(none yet)* |
| `SITE` | *(none yet)* |

A required skill physically reaches a repo by being authored as `Skills/<name>/` here with `cos-install: sibling` in its `SKILL.md` frontmatter; `bootstrap.sh` then installs it into that sibling's `.claude/skills/`, where the `coder`'s skill gate looks.

## Dependencies

Orchestration tooling this vault relies on; the `cos-doctor` skill verifies it (run it to check the environment is ready before launching sub-sessions).

**CoS-core (always required):** `git`, `tmux`, `gh` (authenticated), `claude` (authenticated).

**Additional CLI tools:** *(none yet)*
**Required MCP servers:** *(none yet)*
