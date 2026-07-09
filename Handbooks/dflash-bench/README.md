---
type: reference
tags: [reference, local-llm, speculative-decoding, dflash, dspark, mlx, benchmark, scripts]
created: 2026-07-08
created-at: 2026-07-08T21:40:00-07:00
status: active
---

# DFlash Bench README

Reproducibility scripts for the speculative-decoding measurements in [[DSpark Speculative Decoding on Apple Silicon]]. Kept so the tests can be re-run when DSpark/PARO drafters ship for Qwen3.5/3.6, instead of re-deriving the fiddly setup.

## What each script is

- `sweep.py` — DFlash workload sweep (predictable/mixed/creative) via the z-lab `dflash` MLX library. Args: `<target> <drafter> <label>`.
- `bench_ctx2.py` — DFlash long-context sweep (2K/8K/16K/24K) via z-lab `dflash`. Args: `<target> <drafter> <label>`.
- `dspark_bench.py` — DSpark vs DFlash vs baseline on one target, via the `mlx-dspark` Python API (edit `TARGET`/drafters in-file).
- `dspark_ctx.py` — DSpark long-context sweep via `mlx-dspark` (edit `TARGET`/drafter in-file).

## How to set up the two environments

**z-lab `dflash` (for `sweep.py`, `bench_ctx2.py`)** — source install, plus a transformers pin and a two-line loader patch:
```
git clone https://github.com/z-lab/dflash && cd dflash
uv venv .venv && source .venv/bin/activate && uv pip install -e ".[mlx]"
uv pip install "transformers==4.57.1"          # [mlx] under-pins it; 5.x breaks mlx-lm
# patch dflash/model_mlx.py load_draft():
#   rope_theta=cfg.get("rope_theta") or cfg["rope_parameters"]["rope_theta"]
#   block_size=cfg.get("block_size") or cfg["dflash_config"]["block_size"]
```
Newer mlx-community/lmstudio-community targets declare `tokenizer_class: "TokenizersBackend"` (transformers-5 only) — under the 4.57.1 pin, patch the target's `tokenizer_config.json` to `"Qwen2Tokenizer"` (Qwen3.x uses the Qwen2 BPE tokenizer). Restore it before handing the model to LM Studio.

**`mlx-dspark` (for `dspark_bench.py`, `dspark_ctx.py`)** — isolated CLI; its own env carries transformers 5.x so no tokenizer patch needed:
```
uv tool install mlx-dspark
# run the scripts with its interpreter:
~/.local/share/uv/tools/mlx-dspark/bin/python dspark_bench.py
```
`mlx-dspark` cannot load multimodal `gemma4_unified` targets (mlx-vlm lacks the loader). DSpark drafters auto-resolve only for Qwen3-4B/8B and Gemma-4-12B.

## Reference

- [[DSpark Speculative Decoding on Apple Silicon]] — the findings these scripts produced
- z-lab dflash — https://github.com/z-lab/dflash
- mlx-dspark — https://github.com/ARahim3/mlx-dspark
