import sys, traceback
from mlx_lm import load
from mlx_lm.generate import stream_generate as base_stream
from dflash.model_mlx import load_draft, stream_generate

TARGET, DRAFT, LABEL = sys.argv[1], sys.argv[2], sys.argv[3]
CONTEXTS = [2000, 8000, 16000, 24000]   # 32K+ blows the 30GB Metal buffer on the logits tensor
GEN = 128
FILLER = ("In a distant land there lived many engineers who spent their days building "
          "elaborate machines out of brass and glass, each more intricate than the last. ")
Q = "\n\nBased on the passage above, write a short Python function and explain it."

print(f"\n===== {LABEL} =====\ntarget={TARGET}\ndraft ={DRAFT}", flush=True)
model, tok = load(TARGET)
draft = load_draft(DRAFT)

def make_prompt(n):
    ids = tok.encode(FILLER * max(1, n // 20))[:n]
    return tok.apply_chat_template([{"role":"user","content":tok.decode(ids)+Q}], tokenize=False, add_generation_prompt=True)

# warmup
for _ in base_stream(model, tok, make_prompt(200), max_tokens=8): pass
for _ in stream_generate(model, draft, tok, make_prompt(200), block_size=16, max_tokens=8, temperature=0.0): pass

print(f"{'ctx':>7} {'base dec':>9} {'dflash dec':>11} {'ratio':>7} {'accept/step':>12}", flush=True)
for n in CONTEXTS:
    try:
        p = make_prompt(n); actual = len(tok.encode(p))
        bl=None
        for r in base_stream(model, tok, p, max_tokens=GEN): bl=r
        steps=0; last=None
        for r in stream_generate(model, draft, tok, p, block_size=16, max_tokens=GEN, temperature=0.0): steps+=1; last=r
        acc=last.generation_tokens/steps
        print(f"{actual:>7} {bl.generation_tps:>9.1f} {last.generation_tps:>11.1f} {last.generation_tps/bl.generation_tps:>6.2f}x {acc:>11.1f}", flush=True)
    except Exception as e:
        print(f"{n:>7}  FAILED: {type(e).__name__}: {str(e)[:80]}", flush=True)
print(">> done", flush=True)
