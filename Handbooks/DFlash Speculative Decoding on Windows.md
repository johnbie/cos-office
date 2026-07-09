---
type: handbook
tags: [handbook, local-llm, windows, speculative-decoding, dspark, dflash, deepspec, vllm, llama-cpp, lm-studio, cuda, nvidia, inference]
created: 2026-07-08
created-at: 2026-07-08T00:00:00-07:00
status: active
---

# DFlash Speculative Decoding on Windows

Speculative decoding (a small "drafter" proposes tokens, the target model verifies them — same output, less wall-clock) has a very different shape on Windows than on a Mac. There is **no MLX on Windows** — MLX is Apple-only, so the `mlx-dspark` route from [[DSpark Speculative Decoding on Apple Silicon]] does not apply here at all. This handbook is the Windows run-it reference: which exact command to run for each model type, split across the two runtimes Windows actually has, and where the format/runtime must be matched.

The two things that drive everything below. First, Windows has the **native-CUDA path the Mac lacked**: on an NVIDIA GPU you can run DeepSeek's reference DeepSpec/DSpark and vLLM speculative decoding directly — the same stack the datacenter uses — instead of an MLX port. Second, Windows keeps the **llama.cpp / LM Studio GGUF path**, which is CPU/GPU-portable and does not need CUDA. So the decision is not "which `--drafter`" as on the Mac; it is **"CUDA/vLLM or GGUF/llama.cpp," and then match the drafter to that runtime.** A base-Qwen drafter transfers to its Ornith finetune on either runtime, because a finetune keeps the base architecture and vocab.

## What the Windows paths are

Three ways to run speculative decoding on Windows, in rough order of setup cost:

- **(a) NVIDIA GPU + CUDA → vLLM (native-CUDA path).** vLLM merged native DSpark speculative-decoding support (launched with `--speculative-config '{"method":"dspark", ...}'`); it reuses DeepSeek's reference drafters and the `z-lab/*-DFlash` checkpoints in their native (non-GGUF) format. This is the fastest path and the only one that serves multiple sessions in parallel (continuous batching), but on Windows vLLM effectively runs **under WSL2** — see (c). **UNVERIFIED:** native-Windows (non-WSL) vLLM support for DSpark/DFlash; assume WSL2.
- **(b) llama.cpp / LM Studio on Windows → GGUF drafters.** Runs as `llama-server.exe` / `llama-cli.exe` (or LM Studio's bundled runtime) with a GGUF target + GGUF DFlash drafter. No CUDA required (though CUDA/cuBLAS builds are faster). This is the zero-WSL, works-on-any-Windows-GPU path. **UNVERIFIED:** DFlash is **not yet in upstream llama.cpp** — it lives in forks (`amanning3390/dflash-llama`, `weicj/llama.cpp-dflash-ggml`, the "BeeLlama.cpp" fork) and a claimed upstream build gate of **b9831+**; treat the exact build number and upstream availability as unverified until you check the runtime you actually install.
- **(c) WSL2 as the host for the vLLM/CUDA stack.** The standard way to get (a) on a Windows box: install WSL2 + the NVIDIA CUDA-on-WSL driver, then run vLLM inside the Linux guest. GPU passthrough is transparent; the `/v1` endpoint is reachable from Windows-side tools over `localhost`.

Serving (either runtime) exposes an OpenAI-compatible API — llama.cpp/LM Studio at `http://127.0.0.1:8080/v1` (LM Studio default `:1234`), vLLM at `http://127.0.0.1:8000/v1`. Point any client's `base_url` there.

## What to run for each model type

Each model maps to a **drafter** and the **runtime that drafter's format demands**. GGUF drafter → llama.cpp/LM Studio (b); reference/`z-lab` drafter → vLLM/CUDA (a). Where both exist, pick by which runtime you already have.

### 1. Qwen3 8B / 4B — small, drafter exists both ways

The easiest case: small target, small drafter, both fit any modern GPU. The reference drafter is `z-lab/Qwen3-4B-DFlash` (used as the canonical DFlash example upstream).

llama.cpp / LM Studio (GGUF) — convert the reference drafter to GGUF once, then serve:

```
python convert_hf_to_gguf.py z-lab/Qwen3-4B-DFlash \
  --target-model-dir Qwen/Qwen3-4B --outtype bf16 --outfile Qwen3-4B-DFlash.gguf

llama-server.exe -m Qwen3-8B-Q4_K_M.gguf -md Qwen3-4B-DFlash.gguf \
  --spec-type draft-dflash --spec-draft-n-max 15 -fa on --jinja
```

vLLM (CUDA) — pass the drafter through `--speculative-config`:

```
vllm serve Qwen/Qwen3-8B \
  --speculative-config '{"method":"dflash","model":"z-lab/Qwen3-4B-DFlash","num_speculative_tokens":7}'
```

**UNVERIFIED:** the exact vLLM `method` string for DFlash (`"dspark"` is confirmed merged; the DFlash method name and whether the 4B drafter is the published match for the 8B target are not).

### 2. Gemma-4 12B-it — DFlash drafter, GGUF path

Gemma-4 has published DFlash drafters (the 31B's `gemma4-31b-it-dflash` GGUF is the documented one; a 12B-matched drafter follows the same pattern). Windows GGUF route:

```
llama-server.exe -m gemma-4-12B-it-Q4_K_M.gguf \
  --spec-draft-model gemma4-12b-it-dflash-Q5_K_M.gguf \
  --spec-type dflash --spec-draft-ngl all -fa on
```

**UNVERIFIED:** existence of a **12B**-specific Gemma-4 DFlash GGUF drafter (the tested/published one is the 31B). If none is published for 12B, fall back to prompt-lookup or a plain smaller Gemma draft model.

### 3. Qwen3.6-35B-A3B MoE — reference DFlash drafter (vLLM), or GGUF

The MoE. Official drafter `z-lab/Qwen3.6-35B-A3B-DFlash`. This model's drafter is published as a reference (non-GGUF) checkpoint, so the **vLLM/CUDA path is the primary one**:

```
vllm serve Qwen/Qwen3.6-35B-A3B \
  --speculative-config '{"method":"dflash","model":"z-lab/Qwen3.6-35B-A3B-DFlash","num_speculative_tokens":7}'
```

For the GGUF path, you need a GGUF conversion of the drafter (via `convert_hf_to_gguf.py --target-model-dir`, as in §1) plus a GGUF 35B-A3B target, then serve as in §1 with `--spec-type dflash`. An MoE target benefits from expert-offload (`--n-cpu-moe`) if it does not fully fit VRAM.

### 4. Ornith-1.0-35B — same drafter as its base

Ornith-35B is a light RL post-train of `Qwen3.6-35B-A3B`, so it reuses the **same** `z-lab/Qwen3.6-35B-A3B-DFlash` drafter. Point the target at the Ornith weights, keep the drafter:

```
vllm serve <ornith-1.0-35B repo or local path> \
  --speculative-config '{"method":"dflash","model":"z-lab/Qwen3.6-35B-A3B-DFlash","num_speculative_tokens":7}'
```

The Mac handbook reports the finetune sits slightly below its base on acceptance/speedup (a finetune drifts from the drafter's predictions); expect the same relative behavior on Windows. Numbers are **UNVERIFIED on Windows** — none measured here.

### 5. Ornith-1.0-9B — GGUF drafter published, mind the runtime

The small Ornith is a finetune of **Qwen3.5-9B** (a *3.5* base, one generation below the 35B's Qwen3.6 base). A DFlash drafter is published, and the common one is **GGUF** — which points you at llama.cpp/LM Studio, not vLLM:

- **`onion515/ornith-9b-dflash` is GGUF** (914 MB Q5_K_M, converted from upstream `z-lab/Qwen3.5-9B-DFlash`). It targets **llama.cpp / LM Studio on Windows** and needs a runtime with native DFlash support (see the (b) caveat above).
  ```
  llama-server.exe -m Ornith-1.0-9B-Q4_K_M.gguf \
    -md ornith-9b-dflash-Q5_K_M.gguf \
    --spec-type draft-dflash -fa on --jinja
  ```
  - **LM Studio route (simplest if you already run GGUF):** load `Ornith-1.0-9B-GGUF` as the main model and `onion515/ornith-9b-dflash` as the *draft model*, then enable LM Studio's speculative decoding. **UNVERIFIED:** LM Studio's draft-model UI may not accept a DFlash-type drafter (it historically expects an ordinary smaller same-family model) and needs its bundled runtime new enough to carry DFlash.
- **vLLM route:** use the reference `z-lab/Qwen3.5-9B-DFlash` (non-GGUF) against an Ornith-9B target via `--speculative-config` as in §1/§3.

Rule the 9B makes concrete: **match the format to the runtime.** GGUF target ↔ GGUF drafter ↔ llama.cpp/LM Studio; reference/`z-lab` target ↔ reference drafter ↔ vLLM. You cannot cross the streams.

### 6. Qwen3.5-9B — reference DFlash drafter (note: 3.5, not 3.6)

There is no Qwen**3.6**-9B — the small Qwen is **Qwen3.5-9B** (Qwen3.6 starts at 12B/27B). Official drafter `z-lab/Qwen3.5-9B-DFlash`.

vLLM (CUDA):

```
vllm serve Qwen/Qwen3.5-9B \
  --speculative-config '{"method":"dflash","model":"z-lab/Qwen3.5-9B-DFlash","num_speculative_tokens":7}'
```

For the GGUF/llama.cpp path, convert `z-lab/Qwen3.5-9B-DFlash` to GGUF (as in §1) or reuse the already-converted `onion515/ornith-9b-dflash` GGUF against a GGUF Qwen3.5-9B target (same base architecture) — then serve as in §5.

### 7. Qwen3.6-27B — DFlash drafter both ways (dense — biggest win)

The dense 27B gains most from speculative decoding: dense models run far slower per token than the 35B-A3B MoE, so cutting verification rounds matters more. This is the one model where **both formats are published**, so pick by runtime.

- **GGUF (llama.cpp / LM Studio):** `spiritbuun/Qwen3.6-27B-DFlash-GGUF` or `Ardenzard/Qwen3.6-27B-DFlash-GGUF`.
  ```
  llama-server.exe -m Qwen3.6-27B-Q4_K_M.gguf \
    --spec-draft-model Qwen3.6-27B-DFlash-Q5_K_M.gguf \
    --spec-type dflash --spec-draft-ngl all -fa on
  ```
- **vLLM (CUDA):** reference `z-lab/Qwen3.6-27B-DFlash`.
  ```
  vllm serve Qwen/Qwen3.6-27B \
    --speculative-config '{"method":"dflash","model":"z-lab/Qwen3.6-27B-DFlash","num_speculative_tokens":7}'
  ```

**UNVERIFIED:** the `Ardenzard/Qwen3.6-27B-DFlash-GGUF` repo (carried over from the Mac handbook's list; only `spiritbuun` was confirmed in search).

## How to pick — decision flow

```mermaid
flowchart TD
  q{"Which model?"}
  q -->|"Qwen3 4B/8B"| A["z-lab/Qwen3-4B-DFlash<br/>GGUF or vLLM"]
  q -->|"Gemma-4-12B"| G["gemma4 DFlash GGUF*<br/>llama.cpp/LM Studio"]
  q -->|"Qwen3.6-35B-A3B / Ornith-35B"| B["z-lab/Qwen3.6-35B-A3B-DFlash<br/>(reference → vLLM)"]
  q -->|"Ornith-9B (GGUF)"| H["onion515/ornith-9b-dflash<br/>llama.cpp/LM Studio"]
  q -->|"Ornith-9B / Qwen3.5-9B (vLLM)"| I["z-lab/Qwen3.5-9B-DFlash<br/>vLLM/CUDA"]
  q -->|"Qwen3.6-27B (dense)"| D{"which runtime<br/>do you have?"}
  D -->|GGUF| E["spiritbuun/…-DFlash-GGUF<br/>llama.cpp/LM Studio"]
  D -->|CUDA| F["z-lab/Qwen3.6-27B-DFlash<br/>vLLM"]
  A --> R1
  G --> R1{"GGUF path:<br/>runtime has DFlash?"}
  H --> R1
  E --> R1
  B --> R2{"NVIDIA GPU +<br/>WSL2/CUDA ready?"}
  I --> R2
  F --> R2
  R1 -->|no| Z["update to a DFlash-capable<br/>llama.cpp fork / LM Studio runtime"]
  R1 -->|yes| S1["serve /v1 (:8080)"]
  R2 -->|no| WSL["install WSL2 + CUDA-on-WSL driver"]
  R2 -->|yes| S2["vllm serve /v1 (:8000)"]
```

## How to verify and fall back

- **A/B the speedup:** run the same prompt once without spec-decode and once with it, `--n-predict 400` (llama.cpp) or equal `max_tokens` (vLLM). Compare tokens/sec; output should be identical.
- **VRAM is the budget — target and drafter must BOTH fit.** Unlike the Mac's single unified-memory pool, an NVIDIA GPU has a fixed VRAM ceiling, and anything that spills to system RAM runs at CPU memory-bandwidth (a punishing ~5–20× cliff for a dense target). Rough Q4 footprints: 9B ~5–6 GB, 12B ~9 GB, 27B dense ~16–20 GB, 35B-A3B MoE ~20 GB; a DFlash drafter adds ~1 GB (GGUF Q5_K_M) plus a 32–64K KV cache (~3–5 GB, quantize with `--cache-type-k q5_0 --cache-type-v q4_1` / vLLM FP8 KV to reclaim it). So a 24 GB card (RTX 4090-class) comfortably runs a 9B/12B target + drafter and a 27B/35B-A3B target + drafter tight-but-possible at 4-bit; a dense 27B that does not fit VRAM should use an MoE instead or offload MoE experts (`--n-cpu-moe`). These footprints are **approximate**, carried from the Mac handbook's Q4 table.
- **Fall back to prompt-lookup / plain draft.** If no DFlash drafter matches your format, both runtimes support ordinary (non-DFlash) speculative decoding with any small same-family model as the draft, or prompt-lookup decoding — smaller, situational gains but no special drafter needed.
- **Truthfulness note:** nothing in this handbook was run on Windows — it was authored on a Mac. All commands are constructed from the referenced docs and the Mac handbook's model mapping; verify each against the runtime version you install before relying on it. Items flagged **UNVERIFIED** above are the ones to spot-check first: upstream llama.cpp DFlash availability and the `b9831+` gate, the vLLM DFlash `method` string, native-Windows (non-WSL) vLLM, the 12B Gemma-4 GGUF drafter, LM Studio's DFlash draft-model UI, and the `Ardenzard` 27B GGUF repo.

## Reference

- DeepSeek DeepSpec (reference training/eval codebase for DSpark/DFlash drafters) — https://github.com/deepseek-ai/DeepSpec
- vLLM speculative decoding — https://docs.vllm.ai/en/latest/features/speculative_decoding/ · DSpark support RFC: https://github.com/vllm-project/vllm-ascend/issues/11126
- llama.cpp speculative decoding docs — https://github.com/ggml-org/llama.cpp/blob/master/docs/speculative.md
- llama.cpp DFlash forks — https://github.com/amanning3390/dflash-llama · https://github.com/weicj/llama.cpp-dflash-ggml
- DFlash on llama.cpp walkthrough (BeeLlama.cpp, Gemma-4-31B example) — https://www.datacamp.com/tutorial/how-to-speed-up-local-llms-with-dflash-speculative-decoding
- z-lab drafters — https://huggingface.co/z-lab/Qwen3.6-35B-A3B-DFlash · https://huggingface.co/z-lab/Qwen3.5-9B-DFlash · https://huggingface.co/z-lab/Qwen3.6-27B-DFlash
- Qwen3.6-27B DFlash GGUF — https://huggingface.co/spiritbuun/Qwen3.6-27B-DFlash-GGUF
- onion515/ornith-9b-dflash (Ornith-9B DFlash drafter — GGUF) — https://huggingface.co/onion515/ornith-9b-dflash
- CUDA on WSL2 (NVIDIA driver + WSL setup) — https://docs.nvidia.com/cuda/wsl-user-guide/
- [[DSpark Speculative Decoding on Apple Silicon]] — the Mac counterpart; MLX (`mlx-dspark`) path, per-model `--drafter`, unified-memory constraints
- [[Local LLMs on Apple Silicon]] — hardware constraints, model landscape, the discrete-GPU VRAM math this doc's footprints build on
- [[Diagrams in Plans and Docs]] — vault diagram house standard
