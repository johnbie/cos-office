---
type: handbook
tags: [handbook, hermes, local-llm, agents, self-hosting, memory, profiles, lm-studio]
created: 2026-07-06
created-at: 2026-07-06T14:40:00-07:00
status: active
---

# Hermes Agent

Hermes (Nous Research, MIT-licensed) is a self-improving personal AI agent — persistent memory, auto-generated skills, cron scheduling, and 20+ messaging platforms, running as a daemon on your own hardware against any OpenAI-compatible model endpoint. It matters to this vault for two reasons: it was the explicit design source for [[cos-skillsmith]]'s learn→create→patch→curate loop, and it is a candidate runtime for a local-LLM, offline agent that Claude Code can't be. This handbook captures how it actually works, how to stand it up, and where it sits relative to the CoS harness — so the next session doesn't re-derive it from scratch.

Hermes' official home is `hermes-agent.nousresearch.com` (a nousresearch.com subdomain — the authority) and `github.com/NousResearch/hermes-agent`. Many `hermes-agent.ai` / `.org` / third-party tutorial sites mirror the docs with uneven accuracy; when they disagree with the repo, the repo wins.

## What Hermes is

A complete, self-contained agent runtime — its own daemon, agent loop, SQLite state, memory system, skill library, and context compression. It is a *competitor* to Claude Code as the driving engine, not a component you drop into one. Model-agnostic: runs against Nous Portal, OpenRouter, OpenAI, or any local endpoint (LM Studio, Ollama, vLLM).

**Single-user by design, multi-instance by profiles.** The memory/personalization core models one user. To serve multiple people or purposes you run multiple **profiles** — each a fully isolated Hermes home directory (own `config.yaml`, `.env`, `SOUL.md`, memory, sessions, skills, cron, gateway, and its own bot token). A `coder` profile and a `research` profile never share state. This is Hermes' native analog of the vault's [[Stations]] pattern — persona + scoped tools attached to a config, not a person.

```
hermes profile create coder     # → alias at ~/.local/bin/coder
coder setup && coder chat
hermes profile list
hermes -p coder chat            # or target per-command
```

Clone with `--clone` (fresh memory/sessions) or `--clone-all` (everything but history). If two profiles reuse one bot token, the second gateway fails fast naming the conflict.

## What its memory and context architecture is

Two sharply separated tiers — a small always-loaded core, backed by an unbounded searchable archive. This is the single most transferable idea in Hermes.

```mermaid
flowchart TB
  subgraph InContext["In-context — frozen at session start (~1,300 tok)"]
    mem["MEMORY.md — ~2,200 chars / ~800 tok<br/>facts, conventions, lessons"]
    usr["USER.md — ~1,375 chars / ~500 tok<br/>preferences, identity"]
  end
  subgraph OutOfContext["Out-of-context — queried on demand"]
    db[("SQLite ~/.hermes/state.db<br/>FTS5 full-text, all sessions<br/>~20ms, free, no truncation")]
    skills["Skill library<br/>SKILL.md, loaded only when relevant"]
  end
  session["Live session (working context)"] -->|"session_search"| db
  session -->|"load on relevance"| skills
  InContext -->|"injected once"| session
  session -->|"nudged consolidation / write_approval"| InContext
```

Key properties:

- **Persistent memory is tiny and fixed (~1,300 tokens)** and injected *once* at session start — never changes mid-session, which preserves the model's prefix cache. Edits persist to disk but only appear next session.
- **Bounded capacity forces curation.** At capacity the write tool *rejects* additions and returns current entries, forcing the agent to `replace`/consolidate before adding. No silent unbounded growth. `write_approval` can gate writes behind user sign-off.
- **Session store is unlimited and out-of-context.** FTS5 keyword search returns real stored messages — the mechanism behind "remembers a conversation from 3 months ago" without bloating the prompt. Design principle, quoted: *"1,300 tokens in the system prompt is fast. 100,000 tokens retrieved from a database is slow."*
- **Skills are the third leg.** After a complex task Hermes auto-writes a `SKILL.md`, stored and loaded *contextually* (not in every prompt). Nous claims agents with 20+ self-made skills finish similar tasks ~40% faster/cheaper than fresh instances.

## How long-running sessions work

A session can run for days because context is actively compressed, plus explicit lifecycle commands.

**Automatic compression — two layers watch the fill:**
- **Gateway hygiene at 85%** — safety net before agent processing; catches context piled up between turns (overnight channel accumulation).
- **ContextCompressor at 50%** (configurable) — the primary one, inside the tool loop.

**Four-phase algorithm when it fires:**
1. **Prune old tool results** (no LLM call) — tool output >200 chars outside the protected tail → `[Old tool output cleared to save context space]`.
2. **Protect head + tail** — always keep system prompt + first exchange (`protect_first_n: 3`) and the last ~20 messages (`protect_last_n`, a token budget). Boundaries snap to tool_call/result groups.
3. **Summarize the middle** via an auxiliary LLM with a structured template (Goal, Constraints, Progress, Key Decisions, Relevant Files, Next Steps, Critical Context). The aux model must have a context window **≥** the main model's, or summarization fails silently — a real local-setup trap.
4. **Assemble + update** — head + summary + tail; the prior summary is fed back with "update, don't recreate" so info survives many compactions.

**Lifecycle:** sessions start automatically on any interface, run indefinitely. `/compress` collapses context into a continuation session (same lineage, searchable). `/new [name]` breaks the thread. Resume with `hermes --continue` / `-c "title"` / `--resume <id>`. Gateway auto-reset policies: `idle` / `daily` / `none`; a session with an active background process is never auto-reset, and **before any reset the agent gets one turn to save memories/skills**. `hermes sessions prune` deletes ended sessions (default >90 days). Prompt caching TTL defaults to `5m`; set `cache_ttl: "1h"` for sessions with long gaps. **Model identity is part of the cache key** — swapping models mid-session throws away the cache.

## How to run it (Windows-native or WSL)

As of the April 2026 release, Hermes runs **natively on Windows 10/11 — no WSL, Docker, or Cygwin** (an earlier "WSL-only" belief is wrong). Both paths are supported; the choice is a real tradeoff:

- **Native Windows (EXE):** full CLI/TUI/gateways/cron/dashboard/local-models run natively; installer provisions its own Python 3.11 (`uv`), Node 22, Git; config in `%LOCALAPPDATA%\hermes\`. **Always-on is easier** (no WSL VM lifecycle). Only the dashboard's embedded terminal pane needs WSL2 (POSIX PTY). Best for a **standalone assistant**.
- **WSL2:** real Linux, matches most docs; costs the WSL uptime dance (systemd + a Task Scheduler "at logon" trigger, since the WSL VM dies when the last shell closes) and filesystem discipline (keep `~/.hermes` and repos on the Linux side, not `/mnt/c`). Best when Hermes is **tightly coupled to WSL-based dev work** (operating on repos in the same filesystem/toolchain).

Rule of thumb: personal messaging/cron assistant → native Windows; repo-coupled dev agent → WSL.

### LM Studio integration

The binding constraint: **Hermes requires ≥64,000 tokens of context** for agent/tool use, or it rejects the model at startup.

1. In LM Studio, load a **tool-capable** model (Qwen 2.5/3.6, Llama 3.x, Mistral, Hermes — auto-detected).
2. **Set Context Length ≥ 64000** (gear icon next to the model picker). Budget VRAM/RAM for weights **plus** this 64K KV cache.
3. Start the server (Developer tab → Start Server, or `lms server start --port 1234`). Verify: `curl http://localhost:1234/v1/models` and copy the exact `id`.
4. `hermes model` → select LM Studio → accept `http://localhost:1234/v1` → API key blank or `lm-studio` placeholder → pick the model. Equivalent `config.yaml`:
   ```yaml
   model:
     default: <exact-id-from-curl>
     provider: custom
     base_url: http://localhost:1234/v1
     context_length: 64000
   ```
5. `hermes chat` to verify a tool call. Switch mid-session with `/model custom:<id>`.

Gotchas: connection-refused → server not on 1234; 404/"model not found" → `default` mismatches the LM Studio id; the auxiliary/summarizer defaults to your main model (`auxiliary.*.provider: "auto"`) — good, it sidesteps the "aux ≥ main context" trap as long as you don't point it at a smaller model.

## How multiple people connect to one profile

Session context isolates per user **on some platforms but not others**, and persistent memory does **not** isolate at all:

- **Telegram / Discord DMs** → keyed by **user ID** (separate per-person conversations).
- **Slack** → keyed by **thread**; **Discord channels** → by **channel** (shared conversation).
- **Persistent memory (`MEMORY.md`/`USER.md`) and skills are profile-level — shared across everyone on that profile.** So distinct people on one profile keep separate live sessions but pool one memory/`USER.md`, which muddies a store designed for one user.

Access modes: **allowlist** (production), **DM-pairing** (first DMer claims it), **open** (not recommended). ⚠️ Known issue: the Telegram gateway can default **open-to-all** — set the allowlist before pointing a bot at a shell-capable box.

Practical rule: **share a profile only when users should share a brain** (a team on shared tickets, a family coordinating one household). For genuinely private users/clients → **one profile each**. Hermes has no middle ground (one profile with per-user memory partitions doesn't exist).

## How to reach it over the network

- **Messaging gateways are free and require zero networking.** The gateway connects *outbound* (Telegram polling, etc.), so the bot is reachable from any device on the LAN or the public internet with **no port forwarding, no firewall changes**, even behind NAT. This is the intended access path — 90% of "remote access" needs are solved here.
- **Web dashboard (:9119) and OpenAI-compatible API (:8642)** bind to localhost. To reach them off-box: **SSH tunnel** (`ssh -L 9119:127.0.0.1:9119 …`) for LAN; **Tailscale** (WireGuard mesh) to cover LAN + remote in one step, safely, no exposed ports — install the Tailscale client *inside WSL* if running under WSL. Binding `--host 0.0.0.0 --insecure` + a pinned `HERMES_DASHBOARD_SESSION_TOKEN` works on a trusted LAN/VPN only. **Never** port-forward the dashboard to the public internet — an exposed dashboard is shell/tool execution for whoever gets in.

Tailscale pricing (2026): the **free Personal plan** (up to 6 users, unlimited devices) covers a personal Hermes box + your devices at $0; paid Standard ($8/seat) / Premium ($18/seat) add SSO/SCIM/audit for teams.

## How it relates to the CoS vault

**Inspired-by, not compatible-with.** Hermes is a full runtime; the CoS harness is Claude-Code-native. They're parallel solutions — the vault already hand-built ~80% of Hermes' primitives:

| Hermes | CoS vault |
|---|---|
| `MEMORY.md` + `USER.md` (frozen) | `MEMORY.md` auto-memory + `CLAUDE.md` |
| auto-generated `SKILL.md` library | `Skills/` + [[cos-skillsmith]] |
| `write_approval` gate | "user is decider" rule |
| Curator dedup (autonomous) | weekly/monthly review cadence (human-gated) |
| SQLite FTS5 recall | `Sessions/` records + git history |
| daemon + cron + messaging | poll-based tmux orchestration |
| profiles | [[Stations]] |

Interop surfaces exist but are shallow: both use Markdown `SKILL.md` (close, not identical schemas); Hermes can run against an Anthropic endpoint (so it's a *runtime* choice, not a *model* choice); MCP could in principle serve both. Running Hermes *on top of* the vault would mean two memory systems and two loops fighting over the same repos — not worth it.

**What to borrow now, without adopting Hermes:**
- The **four-phase context compression** (prune tool output → protect head/tail → structured-summary the middle → update-not-recreate) is a good pattern the tmux sub-sessions lack.
- **Bounded-memory-forces-curation** (reject-at-capacity, consolidate via `replace`) is a sharper rule than the current `MEMORY.md` growth story.

**When running Hermes genuinely makes sense:** a **local-LLM, offline** orchestrator — the capability Claude Code can't give. Model selection and hardware math for that live in [[Local LLMs on Apple Silicon]] (the 64K-context requirement above is the binding agent-side constraint on which model fits which tier). If cloud Claude is acceptable, Hermes buys little the vault doesn't already have.

## Reference

- Hermes official — https://hermes-agent.nousresearch.com/ · docs https://hermes-agent.nousresearch.com/docs/
- Hermes repo — https://github.com/NousResearch/hermes-agent
- Memory · Sessions · Profiles · Providers docs — https://hermes-agent.nousresearch.com/docs/user-guide/features/memory · …/sessions · …/profiles · …/integrations/providers
- Windows (WSL2) guide — https://hermes-agent.nousresearch.com/docs/user-guide/windows-wsl-quickstart · Windows native — …/windows-native
- LM Studio integration — https://lmstudio.ai/docs/integrations/hermes
- Tailscale pricing — https://tailscale.com/pricing
- Memory-system deep dive — https://www.glukhov.org/ai-systems/hermes/hermes-agent-memory-system/
- [[Local LLMs on Apple Silicon]] — which model runs on which hardware tier (the 64K-context matrix)
- [[cos-skillsmith]] — the vault's Hermes-inspired self-improving-skills loop
- [[Stations]] — the vault's profile-analog desk pattern
