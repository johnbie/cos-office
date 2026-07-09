---
type: handbook
tags: [handbook, local-llm, apple-silicon, speculative-decoding, dspark, dflash, mlx, lm-studio, inference]
created: 2026-07-08
created-at: 2026-07-08T00:00:00-07:00
status: active
---

# DSpark Speculative Decoding on Apple Silicon

Speculative decoding (a small "drafter" proposes tokens, the target model verifies them — same output, less wall-clock) does run natively on Apple Silicon after all, via **`mlx-dspark`** — an MLX port of DeepSeek's DSpark and z-lab's DFlash drafters. This corrects the earlier belief (see [[Local LLMs on Apple Silicon]]) that DSpark was CUDA-only and unusable on a Mac. This handbook is the run-it reference: which exact command to run for each model type, and when the automatic drafter does *not* exist so you must pass one by hand.

The catch that drives everything below: **`mlx-dspark` only auto-resolves a drafter for the Qwen3 (older) generation and Gemma-4-12B.** The models actually in use here are **Qwen3.6** generation (and Ornith, a finetune of Qwen3.6) — a generation newer than the bundled registry — so for those you must pass `--drafter` explicitly. A base-Qwen drafter transfers to its Ornith finetune because a finetune keeps the base architecture and vocab.

## Bottom line (measured end-to-end, 2026-07-08)

Tested on the reference M4 Pro across Qwen3.5-9B (4-bit + 8-bit), Qwen3.6-27B dense, Qwen3.6-35B-A3B MoE, and Qwen3-8B — DFlash via the z-lab `dflash` library, DSpark via `mlx-dspark`. Verdict:

- **For the models we actually use (Qwen3.5/3.6, Ornith): not worth it today.** Only **DFlash** drafters exist for them, and DFlash on MLX is net-negative at short context and *collapses* at long context (the z-lab library's `O(context)` materialization bug — net-negative by ~8K, OOM ~24–30K).
- **DSpark is the better method** — net-positive on every workload (1.10–1.28× on Qwen3-8B) and, crucially, **no long-context collapse** (parity to 26K, no OOM). So the catastrophic collapse was library-specific, not inherent to MLX. **But DSpark has no drafters for our models** — only Qwen3-4B/8B/14B (+ Gemma-4-12B, itself blocked by the multimodal loader gap).
- **Wins are short-context + high-acceptance only.** Coding is high-acceptance (good) but usually *long context* (bad) — and the benefit is gone by a few K tokens even on supported models. The fast **MoE gains least** (cheap per token).
- **Higher target precision helps** (8-bit beat 4-bit: the drafter has more to amortize and acceptance rises); **quantization competes with spec-decode**.
- **Practical speedup for our models = MTP self-speculative builds** (`Ornith-1.0-9B-MTP`, `Qwen3.5-9B-MTP` — drafter baked in, no missing-drafter problem) plus MLX-over-GGUF / GPU-offload / KV-quant. The 60–85% headline numbers need a rented **NVIDIA GPU**, not the Mac.
- **Revisit when** clean DSpark (or z-lab PARO) drafters ship for Qwen3.5/3.6 — community work on Qwen3.6 has started.

Full measurements, commands, and the decoder-per-test matrix below.

## What is installed

- Installed as an isolated CLI via `uv tool install mlx-dspark` → executable at `~/.local/bin/mlx-dspark` (version 0.3.1 at write time). Ensure `~/.local/bin` is on `PATH`.
- It downloads MLX-format weights from Hugging Face on first use — it does **not** reuse the GGUF files in LM Studio. It *can* load a local MLX model directory (e.g. an LM Studio MLX build) by passing a path to `--model`.
- List the auto-resolving targets any time: `mlx-dspark models`.
- Modes (`--mode`): `dspark` (DSpark drafter) · `dflash` (z-lab block-diffusion drafter) · `lookup` (drafter-free prompt-lookup, works on *any* target, smaller/situational gains) · `baseline` (plain decode, for A/B) · `auto` (best available: dspark → dflash → lookup).

## What to run for each model type

Serving exposes an OpenAI-compatible API at `http://127.0.0.1:8080/v1`; point any client (or LM Studio's OpenAI base URL) there. Swap `serve` for `generate --prompt "..."` to test a single completion instead.

### 1. Qwen3 8B / 4B — auto drafter (bundled)

Drafter resolves automatically; nothing extra to pass.

```
mlx-dspark serve --model mlx-community/Qwen3-8B-8bit --mode auto --max-batch 4 --kv-bits 8
```

### 2. Gemma-4 12B-it — auto drafter (bundled)

Also first-class in the registry — the answer to "does it support Gemma": yes.

```
mlx-dspark serve --model mlx-community/gemma-4-12B-it-8bit --mode auto --kv-bits 8
```

### 3. Qwen3.6-35B-A3B MoE — manual DFlash drafter

Your local model (`~/.lmstudio/models/lmstudio-community/Qwen3.6-35B-A3B-MLX-4bit`, or the HF repo). No auto-resolve — pass the matching drafter. Base `Qwen3.6-35B-A3B-4bit` under MLX DFlash has been measured at ~2.2× / ~91% acceptance.

```
mlx-dspark serve \
  --model mlx-community/Qwen3.6-35B-A3B-MLX-4bit \
  --drafter z-lab/Qwen3.6-35B-A3B-DFlash \
  --mode dflash --kv-bits 8
```

To run the local LM Studio copy instead of re-downloading, set `--model ~/.lmstudio/models/lmstudio-community/Qwen3.6-35B-A3B-MLX-4bit`.

### 4. Ornith-1.0-35B — same drafter as its base

Ornith-35B is a light RL post-train of `Qwen3.6-35B-A3B`, so it reuses the **same** DFlash drafter. Reported ~70% position-0 acceptance, ~3.5 mean accepted tokens, ~1.89× (slightly below the base because it's a finetune). Point `--model` at the Ornith MLX repo, keep the drafter:

```
mlx-dspark serve \
  --model <ornith-35b-mlx-repo-or-local-path> \
  --drafter z-lab/Qwen3.6-35B-A3B-DFlash \
  --mode dflash --kv-bits 8
```

### 5. Ornith-1.0-9B — DFlash drafter exists, but mind the format

The small Ornith is a finetune of **Qwen3.5-9B** (a *3.5* base — one generation below the 35B's Qwen3.6 base), a hybrid linear+full-attention model. A DFlash drafter is published — **but the common one is GGUF, not MLX**, so which path you use depends on format.

- **`onion515/ornith-9b-dflash` is GGUF** (914 MB Q5_K_M, converted from upstream `z-lab/Qwen3.5-9B-DFlash`). It targets **llama.cpp / Ollama / LM Studio**, and needs a llama.cpp runtime with native DFlash support (b9831+). **`mlx-dspark` cannot load it** — it is not MLX.
  - **LM Studio route (simplest if you already run GGUF):** download `Ornith-1.0-9B-GGUF` as the main model and `onion515/ornith-9b-dflash` as the *draft model*, then enable LM Studio's built-in speculative decoding. Unverified: LM Studio's draft-model UI may not accept a DFlash-type drafter (it historically expects an ordinary smaller same-family model) and needs its bundled runtime at b9831+.
- **MLX route (via z-lab `dflash`, not mlx-dspark):** an MLX Ornith-9B target plus the reference `z-lab/Qwen3.5-9B-DFlash` drafter, loaded through z-lab's `dflash` Python library (see §6). Note: `dflash` on MLX is a **scripting/benchmark** library, not a server — to *serve* an OpenAI endpoint use `mlx-dspark serve --drafter …` instead.

MTP alternative (via **mlx-vlm**, not mlx-dspark): `protoLabsAI/Ornith-1.0-9B-MTP` / `phucngodev/Ornith-1.0-9B-MTP`.

Rule of thumb the 9B makes concrete: **match formats.** GGUF target ↔ GGUF drafter ↔ llama.cpp/LM Studio; MLX target ↔ MLX drafter ↔ mlx-dspark. You cannot cross the streams.

### 6. Qwen3.5-9B — use z-lab's `dflash` tool (note: 3.5, not 3.6)

There is no Qwen**3.6**-9B — the small Qwen is **Qwen3.5-9B** (Qwen3.6 starts at 12B/27B). It has an official drafter, `z-lab/Qwen3.5-9B-DFlash`, and MLX target builds exist (`mlx-community/Qwen3.5-9B-MLX-4bit` / `-8bit` / `-bf16`).

Two tools, two jobs — and this is the important distinction:

- **`mlx-dspark serve` = the OpenAI server**, but its bundled registry only auto-resolves the Qwen3-gen/Gemma set. Pass the z-lab drafter by hand: `mlx-dspark serve --model mlx-community/Qwen3.5-9B-MLX-4bit --drafter z-lab/Qwen3.5-9B-DFlash --mode dflash --kv-bits 8`. **Unverified** that its loader accepts the Qwen3.5/3.6 arch — test before relying.
- **z-lab's `dflash` = the reference loader, but a Python library on MLX, NOT a server.** It has no `serve`/`generate` CLI (verified: no console entry points). Use it to *confirm/benchmark* that the drafter accelerates your model:
  ```python
  from dflash.model_mlx import load, load_draft, stream_generate
  model, tok = load("mlx-community/Qwen3.5-9B-MLX-4bit")   # or a local LM Studio path
  draft = load_draft("z-lab/Qwen3.5-9B-DFlash")
  prompt = tok.apply_chat_template([{"role":"user","content":"..."}], tokenize=False, add_generation_prompt=True)
  for r in stream_generate(model, draft, tok, prompt, block_size=16, max_tokens=2048, temperature=0.6):
      print(r.text, end="", flush=True)
  print(f"\n{r.generation_tps:.2f} tok/s")
  ```
  Benchmark harness: `python -m dflash.benchmark --backend mlx …`.

Install `dflash` (MLX): it's a source install, not PyPI —
```
git clone https://github.com/z-lab/dflash && cd dflash
uv venv .venv && source .venv/bin/activate && uv pip install -e ".[mlx]"
uv pip install "transformers==4.57.1"   # the [mlx] extra under-pins transformers; 5.x breaks mlx-lm's AutoTokenizer.register
```

**Two gotchas confirmed on the reference machine (2026-07-08):**
1. The stock `dflash` MLX loader `KeyError`s on the current `z-lab/Qwen3.5-9B-DFlash` config — the drafter ships a newer schema (`rope_parameters.rope_theta`, `dflash_config.block_size`) than `load_draft()` reads. Two-line fix in `dflash/model_mlx.py`: `rope_theta=cfg.get("rope_theta") or cfg["rope_parameters"]["rope_theta"]` and `block_size=cfg.get("block_size") or cfg["dflash_config"]["block_size"]`.
2. Once running, the drafter is **correctly matched and working** — acceptance measured at 4–7 tokens per 16-token verify block (a mismatched drafter would sit near 1.0). But the payoff on the fast 9B is **workload-dependent**, same-prompt baseline vs DFlash (Qwen3.5-9B-MLX-4bit): predictable/structured output (primes list) 48→55 tok/s (**1.13×**, accept 7.4/step); mixed code+prose 48→41 (0.84×, 5.4/step); creative free prose 48→30 (0.63×, 4.1/step). So on a *fast small* target DFlash only wins for highly predictable output, and even then thinly — with good acceptance the limiter is that a cheap-per-token target has little weight-streaming cost to amortize. At the *same* acceptance a slow/dense target (27B) would convert 7 tokens/block into a much larger multiplier. (The multimodal 4-bit target likely caps acceptance slightly below a text-only bf16 target, so these are conservative.) Confirms the rule below: **spec-decode pays off on slow/dense targets, not small fast ones.**
3. **Target precision matters more than target size — the biggest win was the 8-bit 9B, not the dense 27B** (correcting the intuition that slow/dense wins most). Same-prompt sweeps: **Qwen3.5-9B 8-bit** predictable 26.8→58.3 (**2.18×**, accept 8.7), mixed 26.7→50.7 (1.90×, 6.9), creative 27.0→28.3 (1.05×, 4.0); **Qwen3.6-27B dense 4-bit** predictable 14.9→18.6 (1.25×, 7.1), mixed 14.9→13.6 (0.92×), creative 14.6→9.7 (0.66×). Two drivers: (a) **higher target precision → bigger win** — 8-bit weights are 2× the bytes to stream so *baseline* halves (48→27 tok/s), giving the drafter more to amortize, and 8-bit sits closer to the bf16 the drafter was trained on so acceptance rises (7.4→8.7); **quantization and spec-decode are competing speedups** — quantize the target and little is left to save. (b) The win scales with **target-cost ÷ drafter-cost**, not just "is the target slow": the 27B's drafter is itself large (3.5 GB, 27B-derived head), diluting the win despite the slow target; the 8-bit 9B pairs an expensive target with a small 6-layer drafter → best ratio. **Practical upshot:** DFlash runs the 8-bit 9B at ~58 tok/s on structured output — *faster than the 4-bit baseline (48)* — i.e. 8-bit quality at better-than-4-bit speed. Still ~1× on creative/free-form (low acceptance).
4. **DFlash-MLX collapses at long context** — measured decode tok/s (baseline vs DFlash, Qwen3.5-9B-MLX-4bit): 2K ctx 47→35 (0.73×), 20K ctx 41→6 (**0.15×**), 80K ctx baseline fine but **DFlash OOMs — a single 205 GB allocation** at `model_mlx.py:466` (`mx.eval(logits, hidden)`). The community MLX backend materializes **full-sequence** logits/hidden (≈ context × 248K vocab) instead of just the new block, so its cost scales with total context, not block size. **Confirmed on the 8-bit 9B too** (the short-context "star"): 2K 1.28× → 8K 0.71× → 16K 0.34× → 24K 0.10×, OOM >~30K — and crucially **acceptance stayed healthy throughout (4.4–5.3)**, proving the collapse is the implementation flaw, not the drafter. Practical verdict: **DFlash-MLX is not usable for real work** — the win lives only below ~4–8K context (smaller than most real prompts), then becomes a growing net loss and crashes ~30K, regardless of model or precision. Short-context speedup is a curiosity, not a tool, until the `O(context)` materialization is fixed. This is an MLX-backend flaw, not inherent to DFlash (the CUDA/vLLM path is unaffected).
GGUF-in-LM-Studio alternative: pair a GGUF Qwen3.5-9B target with a GGUF DFlash drafter, no Python needed.

### 7. Qwen3.6-27B — official DFlash drafter (dense — biggest win)

The dense 27B is the one that gains most from speculative decoding: dense models run far slower per token than the 35B-A3B MoE (~11 vs ~50 tok/s on the M4 Pro — see [[Local LLMs on Apple Silicon]]), so cutting verification rounds matters more. Official drafter: `z-lab/Qwen3.6-27B-DFlash` (pair with `Qwen/Qwen3.6-27B`). Your LM Studio "Qwen3.6 27B 4BIT MLX 16.08 GB" is the MLX target.

Serve it with `mlx-dspark` (drafter passed by hand); use z-lab `dflash`'s Python API to benchmark first (both per §6):

```
mlx-dspark serve --model <Qwen3.6-27B MLX repo or local LM Studio path> --drafter z-lab/Qwen3.6-27B-DFlash --mode dflash --kv-bits 8
```

Drafter options by format: `z-lab/Qwen3.6-27B-DFlash` (reference, needs MLX build for mlx-dspark) · `spiritbuun/Qwen3.6-27B-DFlash-GGUF` / `Ardenzard/Qwen3.6-27B-DFlash-GGUF` (GGUF, for llama.cpp/LM Studio) · `Hikari07jp/DSpark-Qwen3.6-27B-AEON-draft` (a DSpark+DFlash hybrid draft head tuned on AEON traces — only if you run the AEON-tuned 27B).

If no drafter matches your chosen format, fall back to `--mode lookup` (drafter-free, any target) or the mlx-vlm MTP path with `mlx-community/Qwen3.6-…-MTP-4bit`.

## What the speed-up costs

Speculative decoding is not free, but the costs are mostly not where people fear:

- **Output quality: none, when configured right.** DSpark/DFlash are **lossless** — the target verifies every drafted token, so the emitted text is identical to plain decoding at the same temperature. You are not trading accuracy for speed. (The one caveat: match sampling — greedy target ↔ greedy verify; a mismatch is a config bug, not an inherent cost.)
- **Memory: real.** The drafter's weights (~1 GB for a small DFlash head, more for a larger one) plus its own KV cache sit resident *alongside* the target. On the 48 GB machine that's fine for a 9B/12B and tight-but-ok for a 27B/35B at 4-bit; it's the first thing to give if you're near the memory ceiling.
- **Throughput can go negative.** This is the real trap. Speculative decoding wins only when the drafter's guesses are *accepted* often. On an already-fast MoE (the 35B-A3B runs ~50 tok/s because only ~3B params are active) the target is cheap per token, so a wrong draft's wasted verification can make it a net *loss* — community benchmarks report spec-decode going net-negative on some MoE/GGUF setups. It pays off most on **dense** models (the 27B), where each target token is expensive. Always A/B `baseline` vs `dflash` on your own machine before trusting it.
- **Acceptance drops on finetunes.** A base-model drafter on a finetuned target (Ornith, uncensored, distill variants) predicts less well — hence Ornith-35B's ~1.9× vs the base's ~2.2×. Still a win, just smaller.
- **Compute/energy + setup.** The drafter runs every step (more heat/power for the same tokens), and it's extra moving parts to install, match by format, and keep updated.

Rule of thumb (revised by the measurements in "What is installed"): **worth it when acceptance is high (predictable/structured output) AND the target is expensive per token relative to its drafter — which means higher precision (8-bit/bf16, not 4-bit) and a small drafter.** Quantizing the target competes with spec-decode. MoEs and 4-bit small targets have little to amortize. Always measure — the 8-bit 9B beat the dense 27B, opposite to the naive "slow/dense wins" guess.

## What was measured — decoder per test

Every run on the reference machine (M4 Pro, 48 GB), so results carry their exact decoder. **Common rig:** baseline = plain `mlx_lm` greedy decode; DFlash via z-lab `dflash` (cloned 2026-07-08) with the two-line loader patch (`rope_parameters`/`dflash_config`) and `transformers==4.57.1`; `block_size=16`, `temperature=0`, 200 tokens generated. All decoders are z-lab reference DFlash drafters (safetensors), loaded by the z-lab `dflash` MLX library — **not** `mlx-dspark`.

| Target (model · precision · source) | Decoder (drafter) | Short-context (predictable / mixed / creative), accept/step | Long-context (ratio @ ctx) |
|---|---|---|---|
| Qwen3.5-9B · 4-bit · lmstudio-community (multimodal) | `z-lab/Qwen3.5-9B-DFlash` | 1.13× / 0.84× / 0.63× (7.4 / 5.4 / 4.1) | 0.73×@2K → 0.15×@20K → OOM@80K |
| Qwen3.5-9B · 8-bit · mlx-community | `z-lab/Qwen3.5-9B-DFlash` | **2.18×** / 1.90× / 1.05× (8.7 / 6.9 / 4.0) | 1.28×@2K → 0.71×@8K → 0.34×@16K → 0.10×@24K, OOM >~30K |
| Qwen3.6-27B **dense** · 4-bit · lmstudio-community | `z-lab/Qwen3.6-27B-DFlash` | 1.25× / 0.92× / 0.66× (7.1 / 5.0 / 3.6) | 0.91×@2K → 0.18×@8K → 0.11×@16K → OOM@24K |
| Qwen3.6-35B-A3B **MoE** · 4-bit · lmstudio-community | `z-lab/Qwen3.6-35B-A3B-DFlash` | 1.32× / 1.06× / 0.54× (8.7 / 6.9 / 3.4) | untested (same code path → expect collapse) |

Reading the matrix: (1) short-context win tracks **acceptance**, which tracks **workload predictability** (coding/structured is high) — not model size or dense-vs-MoE (the MoE beat the dense 27B; both lost to the 8-bit 9B). (2) **Higher target precision helps** — the only difference between the two 9B rows is 4-bit→8-bit, which lifted 1.13×→2.18×. (3) **Every model collapses at long context** with acceptance staying healthy throughout — the failure is the MLX backend's `O(context)` materialization, not the decoder.

## DSpark (vs DFlash) — and which models can actually use it

Everything above tests **DFlash** (z-lab drafters via the z-lab `dflash` library). **DSpark** is a different method (DeepSeek's semi-autoregressive drafter, `max_draft` defaults to 2) run via the **`mlx-dspark`** tool — a *different codebase*. Tested head-to-head on `mlx-community/Qwen3-8B-8bit` (baseline = `greedy_generate`; drafters `deepseek-ai/dspark_qwen3_8b_block7` and `z-lab/Qwen3-8B-DFlash-b16`; `mlx-dspark` Python API):

| workload | baseline | DSpark | DFlash | accept/round (DS / DF) |
|---|---|---|---|---|
| predictable | 29.0 | **37.0 (1.28×)** | 25.7 (0.89×) | 2.7 / 3.4 |
| mixed | 28.9 | **33.0 (1.14×)** | 21.0 (0.73×) | 2.4 / 2.7 |
| creative | 26.8 | **29.4 (1.10×)** | 17.5 (0.65×) | 2.1 / 2.3 |

Two findings: **(1) DSpark is net-positive on every workload incl. creative** (DFlash was always negative here) — it wins *despite lower acceptance* because its semi-autoregressive drafting has far less per-round overhead than DFlash's full block. **(2) The catastrophic long-context collapse is library-specific, not inherent to MLX.** DSpark long-context on `mlx-dspark` (metric here is end-to-end incl. prefill, so absolutes drop with context; the *ratio* is apples-to-apples): 2K 0.99× → 8K 0.98× → 17K 0.97× → 26K 0.89×, accept steady ~2.2, **no OOM at 26K**. It degrades *gracefully to parity* — the opposite of the z-lab `dflash` library's 0.10×-and-OOM. So a well-implemented MLX backend stays stable; the collapse documented above is the z-lab `dflash` library's full-sequence materialization bug.

**Which models can use DSpark (the good method) on MLX today:**

| Model | DSpark drafter | Usable on MLX now |
|---|---|---|
| Qwen3-4B / 8B (older) | `deepseek-ai/dspark_qwen3_*` | ✅ yes (short-context win; parity long) |
| Gemma-4-12B | `dspark_gemma4_12b` | ❌ blocked — all MLX builds are `gemma4_unified` (multimodal); `mlx-vlm` lacks the loader |
| Qwen3.5-9B · Qwen3.6-27B · 35B-A3B MoE · Ornith | none published | ❌ DFlash-only (the weak path) |

**Bottom line for the models people actually want (Qwen3.5/3.6, Ornith):** the good method (DSpark) has no drafters for them; the method that *does* (DFlash) doesn't pay off on Apple Silicon. Neither path delivers a usable MLX win today. Practical speedup = **MTP self-speculative** builds (drafter baked in, no missing-drafter / external-overhead problem) — e.g. `Ornith-1.0-9B-MTP`, `Qwen3.5-9B-MTP`. Revisit DSpark when its drafters ship for Qwen3.5/3.6 and `mlx-vlm` gains unified-Gemma support.

## How to pick — decision flow

```mermaid
flowchart TD
  q{"Which model?"}
  q -->|"Qwen3 4B/8B or Gemma-4-12B"| A["--mode auto<br/>(drafter auto-resolves)"]
  q -->|"Qwen3.6-35B-A3B / Ornith-35B"| B["--mode dflash<br/>--drafter z-lab/Qwen3.6-35B-A3B-DFlash"]
  q -->|"Ornith-9B (GGUF)"| H["LM Studio spec-decode<br/>draft = onion515/ornith-9b-dflash"]
  q -->|"Ornith-9B (MLX)"| I["mlx-dspark --mode dflash<br/>drafter = MLX z-lab/Qwen3.5-9B-DFlash*"]
  q -->|"Qwen3.5-9B"| C["--mode dflash<br/>drafter = MLX z-lab/Qwen3.5-9B-DFlash*"]
  q -->|"Qwen3.6-27B (dense)"| D["--mode dflash<br/>drafter = MLX z-lab/Qwen3.6-27B-DFlash*"]
  I --> V
  C --> V
  D --> V
  B --> V{"mlx-dspark loader<br/>accepts the arch?"}
  V -->|no| F["fallback: dflash-mlx<br/>or GGUF + LM Studio"]
  V -->|yes| G["serve /v1"]
```

## How to verify and fall back

- **A/B the speedup:** run the same prompt twice with `generate`, `--mode baseline` then `--mode dflash`, `--max-new-tokens 400`. Server responses also carry `x_mlx_dspark` headers reporting acceptance length and tokens/sec.
- **Unverified caveat — read before relying:** it has *not* yet been confirmed on this machine that `mlx-dspark` 0.3.1's loader accepts a **Qwen3.6-generation** target+drafter (its registry is one generation behind). If it errors on the architecture, use the purpose-built fallback **`dflash-mlx`** (Aryagm / bstnxbt), which is proven on Qwen3.6-35B-A3B, or the mlx-vlm MTP path. Test before trusting §3–4 in a real workflow.
- **RAM:** on the 48 GB reference machine, the 35B-A3B 4bit (~20 GB) plus a DFlash drafter fits, but leave headroom (raise the Metal wired limit only if needed — see [[Local LLMs on Apple Silicon]]).

## Reference

- mlx-dspark — https://github.com/ARahim3/mlx-dspark · https://pypi.org/project/mlx-dspark/
- z-lab/Qwen3.6-35B-A3B-DFlash — https://huggingface.co/z-lab/Qwen3.6-35B-A3B-DFlash
- onion515/ornith-9b-dflash (Ornith-9B DFlash drafter — **GGUF**, for llama.cpp/LM Studio) — https://huggingface.co/onion515/ornith-9b-dflash
- z-lab/Qwen3.5-9B-DFlash (base drafter for Qwen3.5-9B; Ornith-9B derives from it) — https://huggingface.co/z-lab/Qwen3.5-9B-DFlash
- z-lab/Qwen3.6-27B-DFlash (official 27B drafter) — https://huggingface.co/z-lab/Qwen3.6-27B-DFlash · GGUF: https://huggingface.co/spiritbuun/Qwen3.6-27B-DFlash-GGUF · AEON DSpark variant: https://huggingface.co/Hikari07jp/DSpark-Qwen3.6-27B-AEON-draft
- mlx-community Qwen3.5-9B MLX target builds — https://huggingface.co/mlx-community/Qwen3.5-9B-MLX-4bit
- Ornith-9B MTP drafters — https://huggingface.co/protoLabsAI/Ornith-1.0-9B-MTP · https://huggingface.co/phucngodev/Ornith-1.0-9B-MTP
- mlx-community MTP drafters — https://huggingface.co/mlx-community/Qwen3.6-35B-A3B-MTP-4bit
- dflash-mlx (fallback) — https://github.com/Aryagm/dflash-mlx · https://github.com/bstnxbt/dflash-mlx
- Ornith field measurements — https://note.com/samehadaonsen/n/n97e3d6a65cf3?hl=en
- [[DFlash Bench README]] — reproducibility scripts + env setup for every measurement in this handbook
- [[Local LLMs on Apple Silicon]] — hardware constraints, model landscape, LM Studio tuning
