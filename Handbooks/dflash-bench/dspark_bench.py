import traceback
from mlx_dspark.load import load_target, load_drafter, load_dflash
from mlx_dspark.generate import greedy_generate, speculative_generate, dflash_generate

TARGET = "mlx-community/Qwen3-8B-8bit"
DSPARK_DRAFTER = "deepseek-ai/dspark_qwen3_8b_block7"
DFLASH_DRAFTER = "z-lab/Qwen3-8B-DFlash-b16"
GEN = 200
PROMPTS = {
 "predictable (primes)":  "List the first 15 prime numbers, one per line, then explain what a prime number is.",
 "mixed (code+prose)":    "Write a Python function that returns the nth Fibonacci number, then explain it briefly.",
 "creative (free prose)": "Write an imaginative short story about a lighthouse keeper who discovers a door in the sea.",
}

print(f"target={TARGET}\ndspark drafter={DSPARK_DRAFTER}\ndflash drafter={DFLASH_DRAFTER}\n", flush=True)
target, tok = load_target(TARGET, require_tap=True)
dspark_dr = load_drafter(DSPARK_DRAFTER, quantize=False)[0]
dflash_dr = load_dflash(DFLASH_DRAFTER, quantize=False)[0]; dflash_dr.bind(target.model)

def run(mode, prompt):
    if mode == "baseline":
        return greedy_generate(target, tok, prompt, max_new_tokens=GEN, temperature=0.0, apply_chat_template=True)
    if mode == "dspark":
        return speculative_generate(target, tok, dspark_dr, prompt, max_new_tokens=GEN, max_draft_tokens=2, temperature=0.0, apply_chat_template=True)
    if mode == "dflash":
        return dflash_generate(target, tok, dflash_dr, prompt, max_new_tokens=GEN, max_draft_tokens=None, temperature=0.0, apply_chat_template=True)

# warmup
for m in ("baseline","dspark","dflash"):
    try: run(m, "hi")
    except Exception as e: print(f"warmup {m} failed: {e}")

print(f"\n{'workload':<24}{'baseline':>10}{'dspark':>10}{'dflash':>10}   dspark/dflash accept/round", flush=True)
for name, q in PROMPTS.items():
    row = {}
    for m in ("baseline","dspark","dflash"):
        try:
            r = run(m, q); row[m] = r
        except Exception as e:
            print(f"  {name} [{m}] FAILED: {type(e).__name__}: {str(e)[:90]}"); row[m]=None
    b = row["baseline"]; ds = row["dspark"]; df = row["dflash"]
    def tps(r): return f"{r.tokens_per_sec:.1f}" if r else "FAIL"
    def rat(r): return f"({r.tokens_per_sec/b.tokens_per_sec:.2f}x)" if (r and b) else ""
    acc = f"dspark {ds.mean_accept_len:.1f}" if ds else "dspark FAIL"
    acc += f" / dflash {df.mean_accept_len:.1f}" if df else " / dflash FAIL"
    print(f"{name:<24}{tps(b):>10}{tps(ds)+rat(ds):>16}{tps(df)+rat(df):>16}   {acc}", flush=True)
print(">> done", flush=True)
