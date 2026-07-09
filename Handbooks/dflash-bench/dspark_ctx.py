import traceback
from mlx_dspark.load import load_target, load_drafter
from mlx_dspark.generate import greedy_generate, speculative_generate

TARGET = "mlx-community/Qwen3-8B-8bit"
DSPARK_DRAFTER = "deepseek-ai/dspark_qwen3_8b_block7"
CONTEXTS = [2000, 8000, 16000, 24000]
GEN = 128
FILLER = ("In a distant land there lived many engineers who spent their days building "
          "elaborate machines out of brass and glass, each more intricate than the last. ")
Q = "\n\nBased on the passage above, write a short Python function and explain it."

print(f"target={TARGET}\ndspark drafter={DSPARK_DRAFTER}\n(mlx-dspark DSpark long-context test)\n", flush=True)
target, tok = load_target(TARGET, require_tap=True)
dspark_dr = load_drafter(DSPARK_DRAFTER, quantize=False)[0]

def n_tokens(text):
    try: return len(tok.encode(text))
    except Exception:
        try: return len(tok._tokenizer.encode(text))
        except Exception: return -1

def make_prompt(n):
    approx = FILLER * max(1, n // 15)
    return approx[: n * 6] + Q   # ~chars; exact count reported separately

# warmup
try: greedy_generate(target, tok, "hi", max_new_tokens=8, temperature=0.0, apply_chat_template=True)
except Exception as e: print("warmup base fail:", e)
try: speculative_generate(target, tok, dspark_dr, "hi", max_new_tokens=8, max_draft_tokens=2, temperature=0.0, apply_chat_template=True)
except Exception as e: print("warmup dspark fail:", e)

print(f"{'ctx(approx)':>12} {'base':>8} {'dspark':>8} {'ratio':>7} {'accept/round':>13}", flush=True)
for n in CONTEXTS:
    try:
        p = make_prompt(n); actual = n_tokens(p)
        b = greedy_generate(target, tok, p, max_new_tokens=GEN, temperature=0.0, apply_chat_template=True)
        d = speculative_generate(target, tok, dspark_dr, p, max_new_tokens=GEN, max_draft_tokens=2, temperature=0.0, apply_chat_template=True)
        print(f"{actual:>12} {b.tokens_per_sec:>8.1f} {d.tokens_per_sec:>8.1f} {d.tokens_per_sec/b.tokens_per_sec:>6.2f}x {d.mean_accept_len:>12.1f}", flush=True)
    except Exception as e:
        print(f"{n:>12}  FAILED: {type(e).__name__}: {str(e)[:80]}", flush=True)
print(">> done", flush=True)
