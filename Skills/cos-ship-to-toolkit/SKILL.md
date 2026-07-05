---
name: cos-ship-to-toolkit
description: Propagate a vault-proven convention, default, or skill into the cos-tools toolkit so new vaults inherit it (cos-init), existing vaults can migrate (cos-upgrade), and onboarded vaults get it (cos-onboard). Invoke from the orchestrator session after a change has been proven in the office vault (committed to its `main`) and you want it shipped through the three scaffold skills — cos-init (static template + scaffold-copy step + authored CLAUDE.md section), cos-onboard (self-contained install), cos-upgrade (Phase-2 detect + Phase-4 apply) — plus a cos-init/HISTORY.md delta row. Covers de-hardcoding vault paths to placeholders and ships the change as a `coder` tmux sub-session opening ONE PR from origin/main. Not for changes that live only in the vault, and not for sibling-repo feature work unrelated to the toolkit baseline.
---

# cos-ship-to-toolkit

A convention, default, hook, or skill gets *proven* in the office vault first — committed to vault `main`, used, found good. That proof earns it a place in the toolkit baseline, so the next vault `cos-init` scaffolds inherits it, every existing vault can pull it via `cos-upgrade`, and onboarded vaults get it via `cos-onboard`. This skill owns that propagation: it ships the vault-proven change out into `cos-tools` as a single PR, edited consistently across the three scaffold skills plus the `cos-init/HISTORY.md` change-log.

The work runs as a `coder` tmux sub-session in `cos-tools` (per `CLAUDE.md` § Launching a sub-session via tmux). The orchestrator launches, seeds, drives, and verifies it; the **user merges** — sibling-repo merges are the user's call (§ Development flow). The toolkit's three scaffold skills (`cos-init`, `cos-onboard`, `cos-upgrade`) are tightly coupled by this flow: a change that touches one almost always touches all three plus `HISTORY.md`, and the most common failure is editing some-but-not-all of them.

This skill is **vault-only** — it runs in the orchestrator session, not in a sibling. It does **not** carry `cos-install: sibling`.

## When to invoke

Invoke when **all** of these hold:

- A change has been **proven in the office vault** and committed to vault `main` (a new `.obsidian` default, a folder-name convention, a hook, a skill, a CLAUDE.md section).
- You want that change to **reach the toolkit baseline** so new/existing/onboarded vaults all get it.
- The change belongs in the **scaffold baseline** — it's a default every CoS vault should carry, not a one-off.

Do **not** invoke for:

- A change that lives **only in the vault** (a project note, a one-off orchestration decision) — nothing to ship.
- **Sibling-repo feature work** unrelated to the scaffold baseline (e.g. a `cos-tools` bug fix that isn't a convention) — that's ordinary `coder` sub-session work, not this flow.

## The shipping-mechanism decision (do this first — it drives everything)

Before launching anything, classify the proven artifact. Its type picks how it ships, and that choice threads through every later step:

- **STATIC TEMPLATE** — a *fixed* artifact copied verbatim into every vault: a skill (`cos-skillsmith`), a config file (`.obsidian/appearance.json`), a hook (`rewire-claude-dir.sh`). It ships as a file under `cos-init/templates/<dest>/`, copied by a bullet in cos-init's Scaffold step 3.
  - **DE-HARDCODE it.** The vault copy carries vault-specific absolute paths (e.g. `~/cos/cos-office`, or a stale `/mnt/d/cos/cos-office` from another machine). Replace every one with a placeholder (`<vault root>`, a relative path, or a documented token) so the template works in any vault. This is the single most error-prone part — a hardcoded machine prefix shipped to a stranger's vault is a silent bug.
- **AUTHORED / CONTEXTUAL** — an artifact that *varies per vault*: a CLAUDE.md section, an agent role, anything the per-vault author must rewrite to fit. It does **not** ship as a verbatim file. It ships as **spec** added to the relevant `cos-init/authored-prompts/*.md` (e.g. `authored-prompts/claude-md.md` for a CLAUDE.md section), which the per-vault author follows.

Many changes are mixed (a static skill template *and* an authored CLAUDE.md section documenting it — that's exactly what `cos-skillsmith` was). Handle each part by its own type.

## Pre-flight

1. **Confirm the change is proven.** It is committed to office vault `main`. Identify the commit(s). If it's still uncommitted or only on a branch, it isn't proven yet — stop and say so.
2. **Classify the artifact** per the decision above — this is a pre-flight output, not a later step.
3. **Pre-flight `cos-tools` from latest `origin/main`** (§ Launching a sub-session — use the `cd … && git` form, not `git -C`):

   ```sh
   cd ~/cos/cos-tools && git fetch origin && git checkout main && git pull --ff-only
   ```

   **Fail closed** if `pull --ff-only` fails — do not proceed on a diverged local `main`. Stale `main` is the most common coordination failure.
4. **Confirm tooling** — `git`, `tmux`, `gh` (authenticated), `claude`. If unsure, suggest `/cos-doctor`.

## Step 1 — Session record and branch

Per the sub-session protocol, the **session record exists before the sub-session starts**.

Create `Sessions/<YYYY-MM-DD> ship <slug> to toolkit.md` from `Templates/Session Record.md`:

- `host-repo: cos-tools`
- **Goal** — "Ship `<artifact>` to the cos-tools baseline (cos-init / cos-onboard / cos-upgrade / HISTORY)."
- **Bootstrap** — the prompt you'll paste (Step 2).

Commit it to vault `main` and push:

```sh
cd ~/cos/cos-office && git add "Sessions/<YYYY-MM-DD> ship <slug> to toolkit.md" \
  && git commit -m "session: ship <slug> to toolkit" && git push
```

The sub-session creates the branch in `cos-tools`, off `origin/main`, named `YYYY-MM-DD-<slug>` (date = branch creation date). **BINDING (§ Development flow):** never commit to `cos-tools` `main`; the **only** remote-affecting step the sub-session takes unilaterally is `gh pr create --body-file`. Merging, pushing to `main`, releasing are the user's call.

## Step 2 — Launch and seed the `coder` sub-session

Follow `CLAUDE.md` § Launching a sub-session via tmux. Session name `cos-tools`. The bootstrap prompt instructs the `coder` to perform Steps 3–7 below; write it to a temp file and paste via `load-buffer`/`paste-buffer` (never a heredoc). Seed it with: the proven commit(s) and what changed, the artifact classification (static template vs authored, and what to de-hardcode), and the per-skill edit list below.

Capture the conversation ID from `~/.claude/projects/<sanitized-cwd>/`, record it + start time in the session record, commit.

## Step 3 — cos-init edits

Two parts, by mechanism:

- **Static template:** add the artifact under `cos-init/templates/<dest>/` (de-hardcoded — no vault-specific absolute paths). Add a **copy bullet** to cos-init `SKILL.md` Scaffold **step 3** ("Copy static templates into the vault"), in the same shape as the existing `templates/Skills/cos-skillsmith/` and `templates/Hooks/rewire-claude-dir.sh` bullets.
- **Authored/contextual:** add the spec to the relevant `cos-init/authored-prompts/*.md` so the per-vault author produces it (e.g. a new CLAUDE.md section → `authored-prompts/claude-md.md`).
- **Fix now-wrong claims.** Sweep cos-init `SKILL.md` (and the authored CLAUDE.md text it generates) for statements the change invalidates — e.g. a "`Skills/` ships with only its `README.md`" claim once a skill is shipped, or the Finalize sanity-check file list. These stale claims are easy to miss and break the next reader's mental model.

## Step 4 — cos-init/HISTORY.md delta row

Add **one** row to the `## Changed defaults` table (newest first), matching the existing format exactly — columns `Changed | Concept | Former default | Current default | Notes`. Study the existing rows before writing. The **Notes** column MUST state both:

- **(a) the staleness rule** — "a vault lacking `<X>` is **stale** on this delta" (what `cos-upgrade` does about it).
- **(b) the customization carve-out** — "a vault that renamed/extended `<X>` is a **customization** — left untouched."

**CRITICAL — what the HISTORY row does and does NOT do.** The row drives **attribution only**: it is how `cos-upgrade` *detects and classifies* the delta (stale vs customization). It does **NOT** by itself produce apply behavior. `cos-upgrade`'s apply logic is **explicit per-delta** (Step 6 below). Adding a HISTORY row without the matching Phase-2/Phase-4 clauses ships a delta that gets *recognized* but never *applied*. Add both, every time.

If the change *moves* an artifact off a "Never-changed defaults" bullet (e.g. the daily-folder rename moved `Calendar/Dailies/` off that list), update that bullet too — otherwise the attribution heuristic self-contradicts.

## Step 5 — cos-onboard: self-contained install

`cos-onboard` runs **inside an onboarded vault** and **cannot reference `cos-init`'s `templates/`** — those assets won't be present in that context. So the artifact must be installed **self-contained**: mirror the content into the onboard flow, **localized to the onboarded vault's REAL names** (folder names, role names, session-record template, repos folder — all vary per vault).

- Static-template artifact → add a step in cos-onboard Phase 5 (typically under step 2a or alongside it) that authors the artifact self-contained from mirrored content, localized.
- Authored artifact (CLAUDE.md section, etc.) → fold it into the existing Phase 5 step that authors that file (e.g. step 3 for CLAUDE.md), again localized.

Match the existing self-contained pattern cos-onboard already uses for `cos-skillsmith` and the `bootstrap.sh`/`README.md` mirroring.

## Step 6 — cos-upgrade: BOTH detect and apply

Add the delta to cos-upgrade in **two** explicit places (do not rely on the HISTORY row alone — see Step 4):

- **Phase 2 (Diff) — detect clause.** "Does `<artifact>` exist? Stale gap if not." Mapped through the vault's known names. Cite the HISTORY date.
- **Phase 4 (Apply) — apply step.** The explicit migration: copy from `cos-init`'s current `templates/` (or author from the authored-prompt spec), localize to the vault's real names, commit as `cos-upgrade: <what>`. For a static-template artifact, point at `cos-init`'s `templates/<dest>/` as the source of truth and note it's already de-hardcoded. For a rename, follow the per-move-confirmed pattern (the daily-folder rename is the model: `git mv` + every pointer + manifest value + reference sweep).

## Step 7 — Verify before the PR

Drive the sub-session through this checklist (the orchestrator owns the interaction; never hand the turn to the user in tmux):

- [ ] **No hardcoded vault paths** remain in any shipped template — grep the diff for machine prefixes (`/mnt/`, `/Users/`, `/home/`, `~/cos`) and any other vault-specific absolute path.
- [ ] Every **"ships with only…"-type claim** the change invalidated is updated, in both cos-init `SKILL.md` and the authored CLAUDE.md text.
- [ ] **HISTORY row** matches the table format and its Notes column states *both* the staleness rule and the customization carve-out.
- [ ] cos-upgrade has **both** a Phase-2 detect clause **and** a Phase-4 apply step (not HISTORY-only).
- [ ] cos-onboard installs the artifact **self-contained** (no reference to `cos-init/templates/`).
- [ ] Re-read the **whole diff** for stray paths and broken cross-references between the three skills (a path renamed in one skill but not the others).

## Step 8 — PR (the one remote-affecting step)

Commit in **logical units — typically one commit per skill touched** (cos-init template+step, cos-init HISTORY, cos-onboard, cos-upgrade). Push the feature branch. Open **one** PR:

```sh
cd ~/cos/cos-tools && gh pr create --body-file /tmp/cos-ship-<slug>-pr.md
```

The PR body **documents every command run** (§ Development flow) — discovery, the edits grouped by skill, and the verification steps — so a reviewer can reproduce the session from the body alone. The orchestrator then **verifies the PR**; the **user merges** (sibling merges are the user's call).

After the user merges, update the office vault's manifest stamp if appropriate (a folder-map change moves the baseline; a content-identical mirror may leave the stamp — judge per the change), fill the session record's **Termination**, `git mv` it to `Sessions/Archive/`, commit, push.

## Failure modes to handle

- **Stacked PRs — the base-deletion trap.** If you ship several changes as stacked PRs (child branch based on a parent branch), **merge the CHILD first**, or merge the base **without `--delete-branch`**. GitHub auto-retargets a stacked child to `main` only on the base's **merge**, *not* on its **deletion** — deleting a base branch **closes** its stacked child, and a closed PR with a deleted base **cannot be reopened or retargeted**. Recovery: `git rebase --onto main <old-base> <survivor-branch>` (replays only the survivor's own commits; resolve conflicts to keep both sides), then open a fresh PR superseding the closed one. Prefer not stacking at all — one PR per ship is the default this skill targets.
- **Edited some skills but not all.** The three scaffold skills are coupled; a delta added to cos-init but not cos-upgrade ships a default new vaults get but existing vaults can never migrate to. The Step 7 checklist is the guard — run it fully.
- **HISTORY row without apply logic.** The row is attribution only. Without the Phase-2/Phase-4 clauses the delta is detected but never applied. Always add both.
- **Hardcoded vault path shipped in a template.** A `~/cos/cos-office` or `/mnt/d/cos/cos-office` (or any vault-specific path) that survives into `cos-init/templates/` is a silent bug in every vault scaffolded after. De-hardcode at Step 3, verify at Step 7.
- **`cos-tools` `main` diverged at pre-flight.** Fail closed; do not branch off a stale `main`. Resolve the divergence first.
- **Change not actually proven.** If it's only on a branch or uncommitted in the office vault, it hasn't earned a ship. Stop and surface it.

## Reference

- [[cos-skillsmith]] — sibling skill; the orchestrator-drives-the-sub-session shape this skill mirrors, and the canonical worked example of a ship (PR #19)
- [[Session Record]] — template the flow instantiates
- `CLAUDE.md` § Development flow · § Launching a sub-session via tmux · § Driving the sub-session · § Repo codes
- `cos-tools` `skills/cos-init/SKILL.md` (Scaffold step 3) · `skills/cos-init/HISTORY.md` (delta-row format) · `skills/cos-onboard/SKILL.md` (Phase 5) · `skills/cos-upgrade/SKILL.md` (Phase 2 + Phase 4) — the four edit targets
