---
type: handbook
tags: [handbook, diagrams, conventions, mermaid]
created: 2026-06-21
created-at: 2026-06-21T19:58:31-07:00
status: active
---

# Diagrams in Plans and Docs

Plans, sub-plans, tasks, and most vault docs are walls of prose. A dependency graph, an orchestrator↔sub-session handshake, or a track timeline is far faster to grasp as a picture than as a paragraph — but only if the picture lives in the same `.md` file, diffs cleanly in git, and can be produced by an agent without a GUI. This handbook sets the vault's house standard for diagrams and gives a copyable snippet library so the `planner`, `writer`, and `coder` never re-derive the syntax.

## What the house standard is

**Mermaid is the default, and it is native.** Obsidian renders fenced ` ```mermaid ` blocks with no plugin. Mermaid is text, so it diffs cleanly, version-controls like prose, and — critically — an agent can generate it deterministically. Every diagram type in the snippet library below is rendered by Obsidian's built-in engine; nothing here needs a plugin installed.

Alongside Mermaid, lean on the other **native** primitives already in use across the vault: GFM tables, callouts (`> [!note]`, `> [!warning]`, collapsible with `> [!info]-`), task checkboxes, and `![[wikilink]]` transclusion/image embeds. These need no setup either.

**What is *not* for agents:** Excalidraw, Canvas (`.canvas`), and draw.io are human-whiteboard tools. They store as JSON/binary, are GUI-authored, and don't belong in agent-generated plans or tasks. A human may use them for ad-hoc sketching; an agent should never be asked to produce one. **Charts** and **Dataview** are useful but are community plugins (not native) — adopting them is a separate plugin decision, out of scope for this convention.

### When a diagram is warranted

Add a diagram when a **flow, dependency, or timeline is non-trivial** — i.e. when prose would force the reader to hold three or more moving relationships in their head. Concretely:

- A sub-plan with task ordering that isn't a straight line → dependency `flowchart`.
- Any doc describing orchestrator ↔ sub-session interaction → `sequenceDiagram`.
- A plan with parallel tracks or dated milestones → `gantt`.
- A doc about the queue or any lifecycle with states → `stateDiagram-v2`.
- A branch/PR strategy across one or more repos → `gitGraph`.
- A data model (collections, tables, relations) → `erDiagram` or `classDiagram`.

Do **not** add a diagram for a two-step linear flow or a single fact a sentence already conveys. A diagram that restates prose without compressing it is noise.

## How — the snippet library

Seven canonical types. Copy, adapt the labels, keep the fence. Any other Mermaid type (`mindmap`, `pie`, `journey`, …) also renders natively — these seven are just the ones CoS docs reach for most; reach past them when the work calls for it.

### 1. Task dependency — `flowchart`

For sub-plan task ordering where the graph isn't linear. Maps directly to `depends-on:` in task frontmatter.

````markdown
```mermaid
flowchart LR
    T1[01-001 App Skeleton] --> T2[01-002 Payload + Postgres]
    T2 --> T3[01-003 Deploy Pipeline]
    T2 --> T4[01-004 Layout + Home]
    T4 --> T5[01-005 Blog]
    T4 --> T6[01-006 Landing Pages]
```
````

**Scope the graph to the document.** A *sub-plan* shows the whole sub-plan's task DAG. A *task file* shows only that task's local dependency neighborhood — the task plus its direct upstream/downstream — not the entire sub-plan graph repeated. Repeating the identical full DAG across the sub-plan and every task is noise; the reader of a task wants to see what it waits on and what waits on it.

### 2. Orchestrator ↔ sub-session — `sequenceDiagram`

For any doc describing the CoS launch/drive/verify loop. The actors are the orchestrator, tmux, and the sub-session.

````markdown
```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant T as tmux (cos-tools)
    participant S as Sub-session
    O->>O: Write Sessions/ record
    O->>T: new-session + launch claude
    O->>T: paste bootstrap prompt
    T->>S: start work
    loop poll every 15-30s
        O->>T: capture-pane
        T-->>O: progress
    end
    S->>S: implement, verify, open PR
    S-->>O: report DONE + PR link
    O->>O: verify outcome, archive session
```
````

### 3. Plan timeline / tracks — `gantt`

For main plans with parallel tracks or dated milestones. Dates optional; `gantt` also accepts ordering-only sections.

````markdown
```mermaid
gantt
    title Personal Site build
    dateFormat YYYY-MM-DD
    section Track A
    App Skeleton        :a1, 2026-06-21, 3d
    Payload + Postgres  :a2, after a1, 4d
    Deploy Pipeline     :a3, after a2, 3d
    section Track B (deferred)
    Products + Checkout :crit, b1, after a3, 5d
```
````

### 4. Task / queue lifecycle — `stateDiagram-v2`

For docs about the task queue or any state machine. Mirrors the `todo / in_progress / done / failed` folder model.

````markdown
```mermaid
stateDiagram-v2
    [*] --> todo
    todo --> in_progress: agent picks up
    in_progress --> done: verified + committed
    in_progress --> failed: blocked / verify fails
    failed --> todo: re-queued
    done --> [*]
```
````

### 5. Branch / PR strategy — `gitGraph`

For sub-plans or handoffs documenting how branches and PRs flow. One PR = one feature branch off fresh `origin/main`.

````markdown
```mermaid
gitGraph
    commit id: "origin/main"
    branch 2026-06-21-app-skeleton
    commit id: "scaffold"
    commit id: "lint + CI"
    checkout main
    merge 2026-06-21-app-skeleton tag: "PR #1"
```
````

### 6. Data model, relational — `erDiagram`

For database schema / table relationships in code-repo plans (e.g. Postgres-backed work).

````markdown
```mermaid
erDiagram
    USERS ||--o{ POSTS : authors
    POSTS ||--o{ COMMENTS : has
    PAGES ||--o{ BLOCKS : composed-of
    POSTS {
        uuid id PK
        string slug
        bool published
    }
```
````

### 7. Data model, structural — `classDiagram`

For type hierarchies, CMS collections, or object structure where fields and relations both matter.

````markdown
```mermaid
classDiagram
    class Post {
        +string slug
        +Lexical body
        +bool published
        +render()
    }
    class Page {
        +string slug
        +Block[] blocks
    }
    Page "1" o-- "many" Block
    Post --|> Content
    Page --|> Content
```
````

## Reference

- [[Multi-Orchestrator Ping-back]] — example of a handbook documenting an interaction pattern (a candidate for a `sequenceDiagram`).
- Mermaid syntax reference: https://mermaid.js.org/intro/
- Obsidian Mermaid docs: https://help.obsidian.md/Editing+and+formatting/Advanced+formatting+syntax#Diagram
