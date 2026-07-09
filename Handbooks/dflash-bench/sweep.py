import sys, traceback
from mlx_lm import load
from mlx_lm.generate import stream_generate as base_stream
from dflash.model_mlx import load_draft, stream_generate

TARGET, DRAFT, LABEL = sys.argv[1], sys.argv[2], sys.argv[3]
PROMPTS = {
 "predictable (primes)":  "List the first 15 prime numbers, one per line, then explain what a prime number is.",
 "mixed (code+prose)":    "Write a Python function that returns the nth Fibonacci number, then explain it briefly.",
 "creative (free prose)": "Write an imaginative short story about a lighthouse keeper who discovers a door in the sea.",
}
print(f"\n===== {LABEL} =====\ntarget={TARGET}\ndraft ={DRAFT}", flush=True)
model, tok = load(TARGET)
try:
    draft = load_draft(DRAFT)
except Exception as e:
    print(f"!! load_draft FAILED: {type(e).__name__}: {e}", flush=True)
    traceback.print_exc(); sys.exit(1)

for name, q in PROMPTS.items():
    try:
        p = tok.apply_chat_template([{"role":"user","content":q}], tokenize=False, add_generation_prompt=True)
        for _ in base_stream(model, tok, p, max_tokens=6): pass  # warm
        bl=None
        for r in base_stream(model, tok, p, max_tokens=200): bl=r
        steps=0; last=None
        for r in stream_generate(model, draft, tok, p, block_size=16, max_tokens=200, temperature=0.0): steps+=1; last=r
        acc=last.generation_tokens/steps
        print(f"{name:<24} base {bl.generation_tps:6.1f}  dflash {last.generation_tps:6.1f}  ({last.generation_tps/bl.generation_tps:4.2f}x)  accept/step {acc:4.1f}", flush=True)
    except Exception as e:
        print(f"{name:<24} FAILED: {type(e).__name__}: {e}", flush=True)
print(">> done", flush=True)
