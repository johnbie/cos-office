---
type: handbook
tags: [handbook, local-llm, apple-silicon, models, inference, lm-studio, agents, hardware]
created: 2026-07-06
created-at: 2026-07-06T08:50:06-07:00
status: active
---

# Local LLMs on Apple Silicon

Running open-weight models locally is now viable for a real slice of coding and agent work — private, offline, no API cost. This handbook captures what was found while standing local inference up on the reference machine: what the hardware can actually run, which models are worth pulling, how to install and tune them, which open-source agent harnesses drive them, and where a remote GPU host beats a bigger Mac. It also states plainly which parts of the CoS orchestration a local model can and cannot take over.

Reference machine throughout: **MacBook Pro (Mac16,8), Apple M4 Pro — 12-core CPU (8P/4E), 16-core GPU, 48 GB unified memory, ~273 GB/s memory bandwidth, macOS 26.3.1, ~397 GB free disk.** Numbers below are measured on this box unless noted; scale them to whatever machine you run on.

## What the two binding constraints are

Two hardware numbers decide everything, and they are independent:

- **Unified memory caps model size.** macOS defaults the GPU (Metal) wired limit to ~75% of RAM (~36 GB usable on 48 GB). Raise it if needed: `sudo sysctl iogpu.wired_limit_mb=40960` (non-persistent; leave ≥8 GB for macOS).
- **Memory bandwidth caps speed (tok/s), and it is shared across concurrent generations.** Two large models generating at once split the bus — concurrency helps memory-residency, not aggregate throughput. This is the single most important fact for a multi-session harness.

Rough Q4 footprints and observed generation speed on the M4 Pro (273 GB/s):

| Model size | Q4 footprint | ~tok/s (M4 Pro) |
|---|---|---|
| 7–8B | ~5 GB | 40–50 |
| 14B | ~9 GB | 25–30 |
| 30–32B dense | ~18–20 GB | ~11 |
| 30–35B MoE (A3B) | ~20 GB | ~50 |
| 70B | ~40 GB | 4–5 |

MoE models with a small active-parameter count (the "A3B" = ~3B active) run at small-model speed while holding large-model quality — the sweet spot on this hardware.

For comparison, hosted Claude runs far faster because it is on datacenter GPUs, not a laptop memory bus: Haiku ~120–200+ tok/s, Sonnet ~55–90, Opus ~40–75 (no official SLA; load-dependent). No local Mac model catches hosted Claude on speed or capability — local inference is for cheap/offline/private work, not for replacing Opus on hard reasoning.

## What the chip landscape says for upgrades

Apple silicon tiers, on the two axes that matter (max RAM, bandwidth):

| Chip | GPU cores | Bandwidth | Max unified RAM |
|---|---|---|---|
| M4 (base) | up to 10 | 120 GB/s | 32 GB |
| **M4 Pro** (reference) | 16–20 | **273 GB/s** | 64 GB (MBP shipped max 48) |
| M4 Max | 32–40 | 410 / 546 GB/s | 128 GB |
| M5 (base) | 10 | 153 GB/s | 32 GB |
| M5 Pro | up to 20 | 307 GB/s | 64 GB |
| M5 Max | 32–40 | 460 / 614 GB/s | 128 GB |

The generational jump (M4→M5) at each tier is minor (~12% bandwidth). The tier jump is what matters: **Max-tier (either generation) is the real upgrade** — 128 GB + ~550–614 GB/s runs a 70B model *and* a full Docker stack at once, and roughly doubles tok/s. M5 adds per-GPU-core Neural Accelerators for inference. Verdict: pay for RAM and bandwidth, not CPU cores — but a remote GPU host (below) often beats any Mac upgrade for this workload.

## What the model landscape is (mid-2026)

Three things surfaced, each with a different role:

- **Qwen 3.6** (Alibaba, GA April 2026, Apache 2.0) — the default local coder. Native tool-calling, 256K context, multimodal, leads its class on coding benchmarks. Local variants: **27B dense** (higher per-token quality, ~30–36 tok/s) and **35B-A3B MoE** (fast, ~50 tok/s, best for agent loops). Hosted Plus/Max/Flash tiers exist but are cloud-only and partly preview.
- **Ornith 1.0** (DeepReinforce, June 2026, MIT) — agentic coding models, **self-scaffolding** (learns solution + task scaffold jointly in RL). Built for autonomous plan/execute/recover, so it pairs naturally with agent harnesses. Sizes 9B / 31B dense / 35B MoE / 397B MoE. The **397B posts 82.4 on SWE-Bench Verified — above Claude Opus 4.7 (80.8)** — but is remote/datacenter only. The 35B MoE is the local peer to Qwen 3.6-35B; worth an A/B.
- **DSpark / DeepSpec** (DeepSeek, June 2026, MIT) — a speculative-decoding framework (small draft model predicts, big model verifies; 60–85% faster, identical output). It *does* support Qwen3 (pretrained drafters for 4B/8B/14B) and Gemma — but **DeepSpec is CUDA-only**, so it cannot run on Apple Silicon. It belongs on the remote GPU host, not the Mac. On the Mac, use vanilla speculative decoding in LM Studio instead (a lesser version of the same idea).

**Is Qwen 3.6 production-grade?** Qualified. The open weights are genuinely deployable for internal dev agents, prototyping, and private/offline coding, and it keeps code on your infra (a privacy win over hosted APIs). But hosted Claude Opus / GPT-5.x still win on reliability, safety, compliance track record, and SLAs — for customer-facing, regulated, or at-scale paths, stay on hosted frontier models. A self-hosted open model is only as production-grade as the serving stack, evals, and guardrails you wrap around it.

**Model-size sweet spots:** interactive/private → a ~35B MoE (Qwen 3.6 or Ornith) locally; fast concurrent sessions → a 7–9B; flagship coding that rivals Opus → a 397B/72B-class model on a remote GPU box.

## How to install and tune local inference

The stack on the reference machine, and the settings that matter:

- **LM Studio** — GUI model manager + OpenAI-compatible server. Reachable at `http://localhost:1234/v1` (`/v1/models`, `/v1/chat/completions`). Prefer **MLX builds over GGUF on Apple Silicon** — Apple's native framework, ~10–30% faster and better unified-memory behavior. GGUF is for portability off Apple hardware. Quant tiers (35B-A3B example): MLX 4-bit ~20 GB (default, leaves room for Docker), 6-bit ~29 GB (only if the Mac is otherwise free), 8-bit ~38 GB (inference-only machines). The 👍-marked MLX 4-bit is the community default.
- **Context / KV-cache tuning.** LM Studio may load a model at its full max context (Qwen 3.6-35B reports `max_context_length: 262144` = 256K) — the KV cache for that reserves many GB on top of the weights. For coding, **load at 32K–64K, not 256K**: smaller KV cache = more free RAM + faster, and 256K is reserved for whole-subsystem ingestion, not the default. Enable KV-cache quantization (q8 key / q4 value) for long contexts.
- **Ollama** — CLI runner, also Metal/MLX-backed. Already installed on the reference machine with several models pulled. Fine as a second endpoint; same OpenAI-compatible surface.
- **fd + ripgrep** — required by the Pi agent (and generally useful). Pi tries to auto-download them and hits GitHub API 403 (unauthenticated rate limit). Fix once with Homebrew so agents find them on PATH: `brew install fd ripgrep`. Verify: `command -v fd rg`.
- **MLX** (`pip install mlx-lm`, `mlx_lm.server`) — Apple's framework directly; worth benchmarking against LM Studio if you lean on a model daily.

## How the open-source agent harnesses compare

Both drive any OpenAI-compatible endpoint, so both point at LM Studio's `/v1` today and a remote endpoint later by swapping `base_url` — design against the endpoint, not localhost.

- **OpenCode** — the popular, mature choice (Go CLI + TUI, 75+ providers, doesn't store code/context). Full agentic loop. The hands-on coding TUI to drive real edits against a local model. Lowest-risk default.
- **Pi** (`earendil-works/pi`, `npm i -g --ignore-scripts @earendil-works/pi-coding-agent`) — newer, hackable, philosophically close to a CoS harness: a minimal 4-tool core (Read/Write/Edit/Bash) that self-extends, plus a unified multi-provider API and Slack/chat automation. **Skills are first-class and Claude-Code-compatible** — same `SKILL.md` + frontmatter + progressive-disclosure model, and it imports existing skills directly via `"skills": ["~/.claude/skills"]` in settings. **Subagents are not built-in** — Pi deliberately skips them; you add sub-agent behavior via TypeScript extensions or a third-party package.

Use OpenCode for hands-on coding; evaluate Pi when you want a hackable harness to build orchestration around. Aider is the third option — rock-solid, smaller-scope pair-programmer.

Reality check: a local ~35B handles single-file and moderate multi-file edits well (native tool-calling suits both agents) but flails on long autonomous chains where Opus would not. Keep local agents for scoped/offline/private tasks.

## How remote inference and Docker offload fit together

The reference machine's real ceiling is 48 GB: a full local Docker dev stack (~8–14 GB active — MySQL and Elasticsearch dominate; measured empirically) plus a 20 GB model plus macOS plus agent sessions runs tight-but-possible when idle, and breaks down under build load or for 70B-class models. The clean fix is to move both Docker and heavy inference onto a remote host and keep the Mac as a light client.

The target architecture — everything reachable as if local, over one network fabric:

```mermaid
flowchart LR
  subgraph Mac["MacBook (light client)"]
    dev["Editor + agent sessions<br/>(OpenCode / Pi / Claude Code)"]
    small["Small local model<br/>7–9B, offline fallback"]
  end
  subgraph Remote["Remote host (LAN or cloud)"]
    daemon["Docker daemon<br/>(dev stack)"]
    server["Model server /v1<br/>(vLLM + DSpark, or MLX)"]
  end
  dev -->|"docker context (ssh)"| daemon
  dev -->|"base_url → /v1"| server
  small -.->|"fallback when remote down"| dev
  Mac <-->|"Tailscale mesh: socket + /v1 + forwarded ports"| Remote
```

Key points:

- **Model layer is a portable `/v1` endpoint.** LM Studio, Ollama, MLX-server, and vLLM all expose the same OpenAI-compatible API. Tools hold only a `base_url`; flip it from `localhost:1234` to the remote host and nothing else changes.
- **Docker via `docker context (ssh)`** — the CLI/`compose` run against the remote daemon transparently. Catch: bind-mounts resolve on the remote filesystem, so source must be synced (Mutagen) and service ports forwarded back.
- **If the remote box has an NVIDIA GPU, it is a genuine upgrade, not just an offload:** vLLM with continuous batching serves multiple sessions *in parallel* (fixing the shared-bandwidth serialization of a single Mac), and it unlocks **DSpark** (CUDA-only) and flagship models (Ornith 397B, DeepSeek-V4). This is why a remote GPU host beats a bigger Mac for this workload.
- **Tailscale** over raw SSH tunnels — one mesh carries the docker socket, the `/v1` endpoint, and forwarded service ports from any network.

## What a local model can and cannot do in the CoS harness

The CoS orchestration (an orchestrator coordinating scout/scribe/mason/chisel-class sub-sessions from ticket to PR) is unusually well-suited to a local-model pilot, because its safety does not depend on model intelligence: hard rails are enforced by PATH shims (never merge, never push to a sibling's `main`) regardless of what the model attempts, a mandatory review gate catches weak-model code before a PR is ready, and the design degrades gracefully (no hooks → poll backstop; no skills → procedures inline in prompt templates). The harness core is already written against capabilities, not a specific model.

Role-by-role fit for a local ~35B (Qwen 3.6 or Ornith):

- **Implementer / coder (bounded queue tasks): good fit.** Agentic-coding-tuned; Pi/OpenCode can load the same skills. House conventions slip more than Opus but the review gate absorbs it. Small task slices keep the model from having to hold a long thread.
- **Investigator / scout (read-only): good, and the right first pilot.** Low blast radius; judgment calls (weighing a source, validating a claim) are weaker but reviewable.
- **Writer / scribe (docs): decent.** Templates carry the shape; drafts are usable if less polished.
- **Planner / mason (decompose → queue): moderate.** Sequencing is judgment-heavy; expect coarser splits, reviewable.
- **Orchestrator: keep on hosted Opus.** Huge system prompt, long-horizon coherence, delegation/review/governance judgment, precedence rules — exactly where a local 35B degrades. Run *sessions* on other models; keep the orchestrator on Claude Code until a pilot proves the adapter contract.

Realistic verdict: worker roles work on a local model behind the review gate and PATH shims; the orchestrator does not. That is the same hybrid the whole exploration converged on. Concrete lowest-risk first step: a scout-class session on Qwen 3.6 via OpenCode or Pi against a real low-stakes ticket, poll-only monitoring — and if a 397B Ornith or Qwen 3.6 later lands on a remote GPU box, that same pilot gets a far more capable worker for free.

## Reference

- LM Studio — https://lmstudio.ai/ (model catalog, `/v1` server)
- Qwen 3.6 — https://qwen.ai/blog?id=qwen3.6-35b-a3b · https://qwen.ai/blog?id=qwen3.6-27b
- Ornith 1.0 — https://ornith.site/ · https://deep-reinforce.com/ornith_1_0.html · running with OpenCode/Claude Code: https://ai.rud.is/posts/2026-06-27-running-ornith-locally-with-opencode-and-claude-code/
- DSpark / DeepSpec — https://github.com/deepseek-ai/DeepSpec · https://venturebeat.com/orchestration/deepseek-open-sources-dspark-a-new-framework-to-speed-up-llm-inference-by-up-to-85
- OpenCode — https://opencode.ai/docs/
- Pi — https://github.com/earendil-works/pi · skills: https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md
- MLX on Apple Silicon — https://ollama.com/blog/mlx
- Apple M4 / M5 specs — https://en.wikipedia.org/wiki/Apple_M4 · https://en.wikipedia.org/wiki/Apple_M5
- [[Diagrams in Plans and Docs]] — vault diagram house standard
