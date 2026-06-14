---
name: cos-skillsmith
description: Turn a hard-won, systematizable flow into a durable vault skill — or revise an existing skill from live feedback. Invoke from the orchestrator session in a CoS vault when a session just worked through an intense but repeatable procedure (many steps, a dead-end finally solved, a workflow worth never re-deriving), when the user says "make this a skill" / "this skill is wrong, fix it", or during a weekly/monthly/quarterly review sweep. Runs a Q&A draft gate up front, then authors or patches the `Skills/<name>/SKILL.md` in an isolated git worktree via a tmux sub-session, merges direct to vault `main`, re-wires with bootstrap.sh, and pushes. The same flow creates new skills and revises existing ones.
---

# cos-skillsmith

This is how the vault improves itself. When a session works through a procedure that was *hard* (many tool calls, a dead-end finally cracked, a non-obvious sequence) yet *systematizable* (it would recur and is worth not re-deriving), that procedure should become a first-class skill rather than evaporating into a daily note. This skill owns that promotion — and the inverse: when an existing skill proves wrong or incomplete in live use, the same flow patches it.

Two gates, by design: the **Q&A draft** (agreed *before* any session spins up — scope, name, trigger surface, source material) and the **outcome review** (the orchestrator verifies the authored skill before it lands). The authoring itself happens off in an **isolated worktree** so it never collides with the orchestrator's working tree. Per the vault's dev-flow, skills commit **direct to `main`** — no PR ceremony — and the vault pushes to origin by default.

This skill is **vault-only**: it runs in the orchestrator session, not in siblings. It produces skills that *may* be sibling-bound (via `cos-install: sibling`), but it itself is never installed into a sibling.

## When to suggest it (proactive trigger)

The orchestrator should *offer* skillsmithing — not silently fire — when any of these hold. These mirror the signals a learned procedure leaves behind:

- A session just completed a **complex flow (roughly 5+ non-trivial tool calls)** that succeeded and would plainly recur.
- The session **hit errors or dead-ends and found the working path** — the path is the value; capture it before it's lost.
- The **user corrected the approach** mid-flow — the correction is a rule worth encoding.
- A procedure shows up **across two or more session records / dailies** — repetition proves durability.
- **Live feedback on an existing skill**: it misfired, was incomplete, or its `description` failed to recall it when it should have → revise.
- A **cadence review** (weekly / monthly / quarterly) surfaces candidates or stale/overlapping skills (see [Cadence sweep](#cadence-sweep)).

Offer once, concretely ("That tmux-in-worktree recovery we just did is systematizable — want me to skillsmith it as `cos-...`?"). If declined, drop it; don't re-nag the same flow.

## Pre-flight (validate the vault)

Before asking anything:

1. **Confirm cwd is a CoS vault** — `CLAUDE.md` at root and a `Skills/` folder. Missing → stop and say so.
2. **Confirm git state** — `cd /mnt/d/cos/cos-office && git status`. A dirty tree does **not** block (the worktree is isolated and the final merge stages specific paths), but note any uncommitted changes so they aren't mentally attributed to this flow. Confirm `main` is current: `git fetch origin && git status -sb`. If `main` is behind, `git pull --ff-only` before proceeding; fail closed if that fails.
3. **Confirm tooling** — `git`, `tmux`, `claude` available. If unsure, suggest the user run `/cos-doctor`.

## Step 1 — Mode and the Q&A draft gate (gate #1)

Decide the mode, then run the draft. **Nothing spins up until this is settled with the user** — this Q&A *is* the draft.

**Mode A — create.** Ask, in one round where possible:

1. **Name** — `cos-<verb>` or a noun the recall will key on, kebab-case, unique within `Skills/` and against the toolkit's shipped skills (`cos-init`, `cos-onboard`, `cos-upgrade`, `cos-add-repo`, `cos-doctor`, `repo-doctor`, `agent-doctor`). Suggest one.
2. **Description / trigger surface** — the single most important field. It is *how the skill gets recalled*. Draft a description that says **when to invoke** (the situation), not just what it does. A vague description means the skill never fires or fires wrongly. Read the shipped skills' descriptions as the bar.
3. **Source material** — which session record, post-mortem, daily, or live transcript holds the procedure. Name the file(s) or transcript span. The sub-session reads these; it does not author blind.
4. **Sibling-bound?** — does this skill need to run *inside* a registered sibling repo (TOOLS / SKILLS / COURT)? If yes, the SKILL.md gets `cos-install: sibling` and `bootstrap.sh` installs it there. Default: vault-only.
5. **Scope check** — is this genuinely systematizable and recurring, or a one-off? If one-off, say so and stop — a one-shot doesn't earn a skill (a memory or a handbook note may fit better).

**Mode B — revise.** Ask:

1. **Which skill** — the existing `Skills/<name>/`.
2. **What's wrong** — misfired / incomplete / wrong steps / bad recall (`description` didn't match the situation). Capture the concrete failure and the working correction.
3. **Source** — the live transcript or session record showing the failure and the fix.

Write the agreed draft back to the user in 3-5 lines (name, description, mode, source, sibling?) and get a yes before Step 2. This is the gate.

## Step 2 — Write the session record

Per the vault's sub-session protocol, the record exists **before** the session starts — it's how the flow is tracked and re-adopted.

Create `Sessions/<YYYY-MM-DD> skillsmith <name>.md` from `Templates/Session Record.md`. Fill:

- `host-repo: cos-office` (the worktree is a checkout of the vault itself)
- **Goal** — "Author `Skills/<name>/`" (or "Revise `Skills/<name>/` — <failure>").
- **Bootstrap** — the prompt you'll paste (Step 4).

Commit the record to vault `main` immediately:

```sh
cd /mnt/d/cos/cos-office && git add "Sessions/<YYYY-MM-DD> skillsmith <name>.md" \
  && git commit -m "session: skillsmith <name>" && git push
```

## Step 3 — Create the isolated worktree

The authoring session works in its own worktree so it never touches the orchestrator's tree. Branch name follows the vault convention `YYYY-MM-DD-<slug>`:

```sh
cd /mnt/d/cos/cos-office \
  && git worktree add "../cos-office-skillsmith-<slug>" -b "<YYYY-MM-DD>-skillsmith-<slug>"
```

If the worktree path already exists (a prior run), pick a `-2` suffix rather than clobbering.

## Step 4 — Launch and seed the tmux sub-session

Follow § Launching a sub-session via tmux in `CLAUDE.md`. Naming: `cos-skillsmith-<slug>`.

```sh
tmux new-session -d -s cos-skillsmith-<slug>
tmux send-keys -t cos-skillsmith-<slug> \
  'cd /mnt/d/cos/cos-office-skillsmith-<slug> && claude --dangerously-skip-permissions' Enter
```

Build the bootstrap prompt from this skill's `authored-prompts/skill-author.md`, filling the placeholders (mode, name, description, source files, sibling flag). Write it to `/tmp/cos-skillsmith-<slug>.txt`, then:

```sh
tmux load-buffer /tmp/cos-skillsmith-<slug>.txt
tmux paste-buffer -t cos-skillsmith-<slug>
tmux send-keys -t cos-skillsmith-<slug> Enter
```

Capture the conversation ID from `~/.claude/projects/<sanitized-cwd>/` (most recent `.jsonl`), record it and the start time in the session record, commit.

## Step 5 — Monitor and drive

Poll `tmux capture-pane -t cos-skillsmith-<slug> -p | tail -30` every 15-30s. The orchestrator owns every interaction — answer the sub-session's questions yourself per the routing in `CLAUDE.md` (free-form via load-buffer/paste-buffer; TUI prompts via arrow keys). Never hand your turn to the user inside tmux.

The sub-session's job (defined in the bootstrap prompt): read the source material, author or patch `Skills/<name>/SKILL.md` (plus any supporting files) following the vault's documentation conventions and the shipped skills' shape, commit it on the worktree branch, and report `DONE: Skills/<name>/`.

## Step 6 — Verify (gate #2) and land

When the sub-session reports done, **verify before landing**:

- [ ] `Skills/<name>/SKILL.md` exists with `name` + `description` frontmatter; the `description` states *when to invoke*.
- [ ] H1 matches the skill name; body follows the established skill shape (sections, imperative voice).
- [ ] If sibling-bound, `cos-install: sibling` is present.
- [ ] The procedure is faithful to the source material — spot-check the steps against what actually happened.
- [ ] For revise: the failure that triggered this is actually fixed.

Then merge to `main` (direct, no PR), re-wire, and push:

```sh
cd /mnt/d/cos/cos-office \
  && git merge --no-ff "<YYYY-MM-DD>-skillsmith-<slug>" -m "skill: <create|revise> cos <name>" \
  && bash bootstrap.sh \
  && git push
```

`bootstrap.sh` installs the new/changed skill into `.claude/skills/` (and into registered siblings if `cos-install: sibling`). A brand-new skill needs a **session restart** to load — tell the user.

## Step 7 — Tear down and archive

```sh
cd /mnt/d/cos/cos-office \
  && git worktree remove "../cos-office-skillsmith-<slug>" \
  && git branch -d "<YYYY-MM-DD>-skillsmith-<slug>" \
  && tmux kill-session -t cos-skillsmith-<slug>
```

Fill the session record's **Termination** (outcome, the skill path, restart-needed note), `git mv` it to `Sessions/Archive/`, commit, push.

## Cadence sweep

During a weekly / monthly / quarterly review (the Curator role), run a lighter pass instead of waiting for a live trigger:

- Scan recent session records, post-mortems' **Corrective actions**, and dailies for recurring procedures not yet skilled → suggest create.
- Scan `Skills/` for **overlap** (two skills covering the same ground → propose consolidation) and **staleness** (a skill whose procedure no longer matches reality → propose revise/archive).
- Surface candidates to the user; each accepted one runs the full flow above. Don't auto-author from the sweep — it only nominates.

## Failure modes to handle

- **Source material thin or contradictory** → don't author blind. Tell the user what's missing and either gather it or narrow the skill's scope.
- **Worktree won't merge fast-forward** (orchestrator advanced `main` meanwhile) → the `--no-ff` merge still applies; resolve any conflict in `Skills/<name>/` specifically, never with `git add -A`.
- **Sub-session stalls at a permission prompt** → it was launched with `--dangerously-skip-permissions`; if it still stalls, drive the TUI per `CLAUDE.md`.
- **User wants a PR gate after all** → swap Step 6's merge for `gh pr create --body-file` against the vault and leave the branch up for review. (The vault's default is direct-to-main; this is the opt-in exception.)
- **Declined / one-off** → no session record, no worktree. Optionally drop a one-line memory so the same flow isn't re-pitched next time.

## Reference

- [[Session Record]] — template the flow instantiates
- [[Post-Mortem]] — a prime source of skillsmith candidates (its Corrective actions)
- `CLAUDE.md` § Launching a sub-session via tmux · § Driving the sub-session · § Development flow · § Calendar cadence
- `Skills/README.md` — how `Skills/<name>/` wires into `.claude/skills/` via `bootstrap.sh`
