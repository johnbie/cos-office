# Bootstrap prompt — cos-skillsmith authoring sub-session

The orchestrator fills the `<…>` placeholders, writes the result to `/tmp/cos-skillsmith-<slug>.txt`, and pastes it as the sub-session's first message. The sub-session runs in an isolated worktree of the vault (`/mnt/d/cos/cos-office-skillsmith-<slug>`), on branch `<YYYY-MM-DD>-skillsmith-<slug>`.

Keep the prompt self-contained: the sub-session has no memory of the Q&A draft beyond what is pasted here.

---

You are authoring a Claude Code skill for the Chief-of-Staff vault. You are in an isolated git worktree of the vault; work only here and commit only to this branch.

**Mode:** `<create | revise>`
**Skill name:** `<name>`
**Target:** `Skills/<name>/SKILL.md`
**Sibling-bound:** `<yes → add `cos-install: sibling` to frontmatter | no>`

**Agreed description (the recall surface — refine but keep its intent):**
> <description from the Q&A draft>

**Source material — read these in full before writing; do not author blind:**
- <path/to/Sessions/...md or Post-Mortems/...md, or a pasted transcript excerpt>
- <...>

## What to do

1. **Read the source material** and extract the actual procedure that was performed — the real commands, paths, decision points, and the dead-ends-then-fix where relevant. Fidelity to what actually happened matters more than polish.
2. **For revise mode:** read the existing `Skills/<name>/SKILL.md` first. Make the *targeted* change that fixes the reported failure — prefer surgical edits over rewrites. If the failure was bad recall, the fix is usually the `description`.
3. **Author `Skills/<name>/SKILL.md`** following the vault's documentation conventions (`CLAUDE.md` § Documentation conventions) and the shape of the toolkit's shipped skills (`/mnt/d/cos/cos-tools/skills/cos-*/SKILL.md` are the bar):
   - Frontmatter: `name` and a `description` that states **when to invoke** (the situation that should recall it), not merely what it does. Add `cos-install: sibling` only if sibling-bound.
   - H1 matches `<name>`. An intro paragraph stating why the skill exists. Imperative, sectioned body (pre-flight / inputs / steps / failure modes as fits). Concrete commands and paths, not hand-waving.
   - Supporting files (`authored-prompts/`, `references/`, `templates/`) only if they earn their place.
4. **Commit** on this branch, staging specific paths only — never `git add -A`:
   ```sh
   git add "Skills/<name>/"
   git commit -m "skill: <create|revise> <name>"
   ```
5. **Report** exactly:
   ```
   DONE: Skills/<name>/
   ```
   or, if you cannot proceed (source too thin, scope unclear):
   ```
   BLOCKED: <one-sentence reason and what you need>
   ```

Do not merge, push, run `bootstrap.sh`, or touch anything outside `Skills/<name>/`. The orchestrator verifies and lands your work.
