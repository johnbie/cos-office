---
type: sub-plan
tags: [plan]
created: {{date}}
created-at: {{date:YYYY-MM-DD}}T{{time:HH:mm:ss}}
status: draft
project: 
target-repo: 
---

# {{title}}

One unit of work in a project — typically one PR, one feature branch. Lives under `Projects/Pending/<Project>/Sub-plans/`.

## Goal

What this sub-plan ships, in one sentence.

## Context

Why this work is needed and how it connects to the project's main plan. Link the main plan.

## Approach

The chosen approach. Trade-offs called out explicitly. Alternatives considered (briefly).

## Tasks

Numbered, each one a single commit on the sub-plan's feature branch.

1. 
2. 

## Diagram

Optional. Include a Mermaid diagram when task ordering isn't linear (dependency `flowchart`) or the work has a non-trivial flow/timeline. Delete this section if a sentence already conveys it. See [[Diagrams in Plans and Docs]].

```mermaid
flowchart LR
    T1[01-001 ...] --> T2[01-002 ...]
```

## Verification

How we know it worked. Smoke tests, queries, manual checks.

## Reference

- 
