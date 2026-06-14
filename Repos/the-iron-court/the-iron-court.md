---
type: repo
tags: [repo, the-iron-court]
created: 2026-06-14
status: active
repo-path: ../the-iron-court
repo-code: COURT
kind: writing
---

# the-iron-court

The Iron Court is a hands-on **guide** — effectively a short book — on building an AI harness that progressively replaces a developer in the software-development pipeline, one delegation at a time, until it runs ticket work end-to-end with human approval only at decision gates. It is itself an Obsidian vault of Markdown, authored for readers who are comfortable on the command line. Thematically it is the public, teach-it-yourself sibling of this project: where [[cos-tools]] *implements* the Chief-of-Staff vault pattern as installable skills, The Iron Court *explains* the underlying orchestrator-plus-specialized-agents architecture so a reader can assemble their own. One of its own drafts (`drafts/cos-vs-iron-court.md`) draws exactly that distinction.

## What

The repo is early — the README describes the intended final shape, but only the README and a `drafts/` folder exist on disk so far.

```
the-iron-court/
├── README.md                      # pitch, audience, the four-phase journey, tool list
├── drafts/
│   ├── cos-vs-iron-court.md        # how a "proper" AI Chief of Staff differs from what this builds
│   └── naming-your-court.md        # name ideas for a reader's own harness, by metaphor
└── .obsidian/                      # vault config (app/appearance/core-plugins)
```

Planned structure, per the README (not yet present):

- `chapters/` — the progressive guide, in order, starting `01-single-task-agent`
- `patterns/` — reusable architecture patterns and templates
- `reference/` — tool setup guides, configuration examples
- `samples/` — example configs, scripts, session transcripts

The four-phase arc the book teaches: **single-task agent** → **task creation** → **plan creation** → **discovery** (full investigate → plan → implement → PR cycle with human gates). Tools assumed: Claude Code, Obsidian, git, tmux, `gh`, `jq`, GNU Stow; MCP servers introduced optionally later.

## How

- **Authoring** — plain Markdown; open as an Obsidian vault for backlinks/graph/rendered diagrams, or read the files directly. Work-in-progress prose lives in `drafts/`; finished material is meant to graduate into `chapters/` etc.
- **Publish / render** — not documented. No build script, CI, or render command in the repo yet. To be filled in when discovered.
- **Remote** — `git@github.com:johnbie/the-iron-court.git` (personal `johnbie` account, not the meetsoci org). Branch `main`.
- **Integration with this project** — purely conceptual, not a code dependency. It documents the same pattern this vault and [[cos-tools]] embody, so it is a useful reference and a candidate for cross-pollination (terminology, the orchestrator/sub-session model, the approval-gate framing). As a `kind: writing` sibling it does **not** run a `coder` sub-session; vault work against it is writing/editing, not implementation.

## Reference

- The Iron Court on GitHub — https://github.com/johnbie/the-iron-court
- [[cos-tools]] — the toolkit that implements the CoS vault pattern this guide explains
- [[skills]] — the public, agent-agnostic Agent Skills sibling
