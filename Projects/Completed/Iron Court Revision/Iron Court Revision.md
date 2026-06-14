---
type: project
tags: [project, the-iron-court, writing, documentation]
created: 2026-06-14
created-at: 2026-06-14 01:42:25-07:00
status: completed
stage: shipped
completed: 2026-06-14
---

# Iron Court Revision

A revision/improvement initiative for the [[the-iron-court]] sibling — the public, teach-it-yourself **book** about the Chief-of-Staff agent harness. This note captures the review that motivated the work and the plan settled on with the user, so a future session (or a `writer` sub-session against the book) starts from the same context. The book is a `kind: writing` repo with its own GitHub remote (`johnbie/the-iron-court`); revisions ship as feature branches + PRs there.

## What this project is

The Iron Court is a 7-chapter progressive narrative — *"train the AI to succeed you"* — that teaches a reader to **hand-build** an AI agent harness, one delegation at a time. What we actually built and ship is [[cos-tools]] + this [[cos-office]] vault: the same philosophy, **productized and automated**. This project makes the book true to that relationship without flattening what makes it work.

**Two decisions are locked (with the user):**

1. **Positioning** — The Iron Court is *public docs for the real system*. Revisions bend the book toward the truth of `cos-tools`, not toward defending an independent design.
2. **Reconciliation model** — *Two-track + graduation*. The book is the **manual track** (build it by hand); `cos-tools` is the **automated track** (the skills). Preserve the book's principle-first, build-by-hand pedagogy **and its narrative**; add a graduation path that maps the hand-built court onto `cos-tools`.

**A third, sharpening constraint (user steer):** The book tells a *story* (the Court, the guild of specialists, the Prince who succeeds you), and **not everything maps cleanly to cos — deliberately**. So the work is **bridge, not converge**: keep the book's names/metaphor/mechanisms; build an honest mapping that names the loose joints rather than renaming to force a 1:1.

## The book as it stands (re-grounded)

> ⚠️ The first-pass review was done on a **stale local checkout** (2 of 13 files; the rest assumed empty). Corrected after pulling the user's April work. Three earlier conclusions were reversed: **keep GNU Stow** (it's the manual-track deploy tool), **worktrees are intentional** (principle #1 "worktree lock", not drift), and **jq necessity is track-dependent** (the book's JSON `sessions.json` state justifies it; cos-tools' markdown state does not).

Content: `README.md`, `chapters/00`–`06`, `docs/{principles,prereqs,permissions,cos-vs-iron-court,naming-your-court}.md`, `drafts/chapters-outline.md`.

The narrative arc (each chapter = one delegation handed off):

- **00 The Idea** — pitch, audience, the 7 principles, the journey table.
- **01 The Court** — build the vault (Obsidian + git + GNU Stow + root CLAUDE.md).
- **02 The Scope** — first delegation: `chisel` executes one task end-to-end. `queue/done/`.
- **03 The Split** — `mason` decomposes plans into a serial task queue (`queue/{todo,in-progress,done,failed}/`).
- **04 The Plan** — `scribe` writes plans as artifacts (`plans/{todo,done}/`).
- **05 The Discovery** — `scout` investigates; MCP for trackers; `gh`; two-session (discovery vs coding) split.
- **06 The Prince** — the orchestrator that governs in your absence (`roles/prince/` + `sessions.json` + `dailies/`).

## Book ↔ cos-tools mapping (and where it doesn't map)

| Book (The Iron Court) | cos-tools / cos-office | Joint |
|---|---|---|
| `chisel` (implement) | `coder` | clean |
| `mason` (decompose) | `planner` | loose — planner also sequences |
| `scribe` (write plans/docs) | `writer` | loose |
| `scout` (investigate) | *(no agent)* — folds into planner/coder or an Explore subagent | **no map** |
| `prince` (orchestrator agent) | the orchestrator **session** (not a subagent) | **no map** |
| `stow/` + GNU Stow (manual) | `bootstrap.sh` auto-map + `cos-install: sibling` + rewire hook | automated equiv |
| `queue/{todo,in-progress,done,failed}/` | `Projects/Pending/<P>/Tasks/{todo,in_progress,done,failed}/` | model differs (flat vs project-scoped) |
| `plans/{todo,done}/` | `<Project>/Main Plan.md` + `Sub-plans/` | model differs |
| `discoveries/` | *(no folder)* — write-ups in `Repos/<>/Drafts` / docs | **no map** |
| `roles/prince/sessions.json` (gitignored JSON) | `Sessions/` markdown records (git-tracked) | differs (cos is more plaintext-pure) |
| `dailies/` (flat) | `Calendar/Daily→Weekly→Monthly→Quarterly→Yearly` | cos adds strategy ladder |
| `TICKET_YYYY-MM-DD_NNN_slug.md` | `<CODE> <NN>-<YYY> <Slug>.md` | differs |
| feature branch, one session per repo (worktree locking removed 2026-06-14) | tmux sub-session + feature branch (sub-plan=PR, subtask=commit) | aligned |
| scope: ticket → PR | broad CoS: any repo kind + PARA + calendar | cos is wider |
| *(not mentioned)* | the `cos-*` skills + `repo-doctor` / `agent-doctor` | book gap |

The 7 principles, by contrast, map **cleanly** onto this vault's CLAUDE.md — the philosophy is shared; only the vocabulary, taxonomy, deploy mechanism, and scope diverge.

## The plan

**P1 — De-invert the scope story. ✅ Shipped 2026-06-14** (book `main` `05788d1`, `d3cc958`, pushed). Rewrote `docs/cos-vs-iron-court.md` (now "Chief of Staff and The Iron Court"): three-way clarification (industry full CoS / this system / the book), broad CoS reframed as real-and-shipped not aspirational, story-voice preserved, subset/superset isomorphism dropped, stale claims fixed (goal-tracking = the calendar ladder; multi-kind repos; the productized agents; comms = current non-goal reachable via MCP), and a "what maps, and what doesn't" section naming the no-map joints. Did **not** name `cos-tools` or its skills (deferred to P3 — see disclosure flag). Also removed worktree-locking from the book per user (principles #1 → "one session on a feature branch"; dropped "worktrees" from the `README`/`ch00` tools tables). Still open within P1: the `jq`-serves-JSON-state footnote in tooling docs — minor, fold into P3 or a follow-up.

**P2 — Bridge, don't converge. ✅ Shipped 2026-06-14** (book `main` `1517612`, pushed). Authored `docs/the-toolkit.md` — a standalone mapping reference: roles / structure / mechanisms tables (Court → cos-tools, with a "how clean" column), an explicit **no-map** section (`scout`, the Prince-as-session, `discoveries/`), a "what the toolkit adds beyond the Court" section, and "what stays identical" (the 7 principles). **No renames** — the doc is framed as a dictionary, the Court keeps its names. Linked from `cos-vs-iron-court.md`. Names `cos-tools`/`cos-office` (safe — book repo private; see disclosure flag). The narrative *how-to-adopt* walk-through is deferred to P3, which will link this reference.

**P3 — The graduation chapter. ✅ Shipped 2026-06-14** (book `main` `aa71edb`, pushed). Added `chapters/07-the-realm.md` — "The Realm": court→realm widening, the `cos-*` skill catalog (`cos-init / cos-add-repo / cos-onboard / cos-upgrade / cos-doctor` + `repo-doctor` / `agent-doctor`), adoption path (`cos-doctor` → `cos-onboard` your hand-built court → `cos-add-repo`), the mapping-reference link, and the "toolkit owns plumbing, you own judgment" close. Updated `drafts/chapters-outline.md` (seven→eight chapters, added the §7 entry) and wired ch6→ch7 nav. Names `cos-tools`/`cos-office`/the skills — **safe while the book repo is private; the disclosure flag now bites before any public release.**

**P4 — Polish. ✅ Shipped 2026-06-14** (book `main` `aa45249`, pushed). (a) `naming-your-court` linked from ch7's close (already linked from ch1); (b) added a §7 "The Realm" row to ch0's journey table (README points readers to ch0, so no separate README change needed); (c) `prereqs.md` `jq` note now explains it serves the Court's JSON session state, with the toolkit's markdown alternative forward-linked.

## Outcome

All four phases shipped to `johnbie/the-iron-court` `main` (commits `05788d1`, `d3cc958`, `1517612`, `aa71edb`, `aa45249`). The book now reads as the **manual track / story** of the same system `cos-tools` automates: scope de-inverted, worktree-locking removed, an honest `docs/the-toolkit.md` mapping reference, and `chapters/07-the-realm.md` graduating the reader to the toolkit. The narrative (Court / guild / Prince) is intact; nothing was renamed. **Revision work complete.**

Two items survive the project, tracked in [[2026-06-14]] (neither is book-editing):

- **Disclosure decision** — the book now names `cos-tools` (private) throughout; resolve before any public release of the (currently private) book repo.
- **TOOLS chore** — drop `jq` from `cos-doctor`'s recommended deps (separate repo).

### Decisions resolved (2026-06-14)

- **Worktree locking → removed for now.** The book no longer teaches worktree-lock; it uses one session on a feature branch, aligning with the shipped flow. ("For now" — revisit if worktrees return.)
- **PR cadence on `johnbie/the-iron-court`.** Push directly to `main`, no PR ceremony (user's personal, private repo).

### Open flags

- **Public/private disclosure (gates P3).** The book repo is currently **PRIVATE**, but its self-positioning is "public, teach-it-yourself," and `cos-tools` is a **private** repo ([[repo-posture]]). P3's graduation chapter would name `cos-tools` and its skill catalog. While the book stays private this is safe; **before the book is made public, naming `cos-tools` crosses the private→public boundary** — confirm with the user then (open-source cos-tools? document the pattern without the private name?). P1 deliberately avoided naming it.

## Related follow-up (separate repo)

- **TOOLS:** remove `jq` from `cos-doctor`'s CoS-specific recommended deps (keep at most a rewire-hook footnote — it has a `grep` fallback); `repo-doctor` surfaces `jq` organically per-repo, `agent-doctor` never applies. Logged in [[2026-06-14]]. Not part of this project.

## Reference

- [[the-iron-court]] — the book repo
- [[cos-tools]] — the productized system the book documents
- [[cos-office]] — vault root
- The Iron Court on GitHub — https://github.com/johnbie/the-iron-court
