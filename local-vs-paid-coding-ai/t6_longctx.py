"""T6 long context: the whole Textualize/rich repo (code + docs, commit 3a109cc) pasted into ONE prompt.
    python3 t6_longctx.py gpu|mac
Question: list every class that defines both __rich_console__ and __rich_measure__ (answer key: longctx/rich_answer_key.json, 18 classes, built with ast).
Scored: found (of 18), invented (named classes that don't define both), prompt tokens, prefill + total seconds. Results: runs/t6-<config>.json"""
import json, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "longctx/rich"
KEY = json.loads((ROOT / "longctx/rich_answer_key.json").read_text())
import os

def _load_local_env():   # optional, gitignored: KEY=value lines (GPU_URL, MAC_URL, MAC_TOKEN, GPU_SSH)
    f = Path(__file__).resolve().parent / "local.env"
    if f.exists():
        for line in f.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
_load_local_env()
GPU_URL = os.environ.get("GPU_URL", "http://127.0.0.1:8080")          # llama.cpp server on the NVIDIA box
GPU_TOKEN = os.environ.get("GPU_TOKEN", "local")
MAC_URL = os.environ.get("MAC_URL", "http://127.0.0.1:8000")          # oMLX on the Mac
MAC_TOKEN = os.environ.get("MAC_TOKEN", "local")
cfg = sys.argv[1]
url, token = (GPU_URL, GPU_TOKEN) if cfg == "gpu" else (MAC_URL, MAC_TOKEN)

import os
SKIP = [x for x in os.environ.get("T6_SKIP", "").split(",") if x]   # e.g. T6_SKIP=tests: library + docs, no test suite (623K tokens)
LIB = os.environ.get("T6_LIB") == "1"   # library code only: rich/*.py (421K tokens, fits the 3090)
files = sorted(p for p in REPO.rglob("*") if ".git" not in p.parts and ((p.suffix == ".py" and p.relative_to(REPO).parts[0] == "rich") if LIB else (p.suffix in (".py", ".md", ".rst") and not any(s in p.parts for s in SKIP))))
import random, string
NONCE = os.environ.get("T6_NONCE") == "1"   # random first line so a prefix cache can't reuse an earlier run (cold timing)
corpus = (f"Run id: {''.join(random.choices(string.ascii_letters, k=12))}\n\n" if NONCE else "") + "\n\n".join(f"===== FILE: {p.relative_to(REPO)} =====\n{p.read_text(errors='ignore')}" for p in files)
question = ("Above is the entire source and documentation of the Python library 'rich'. Using only that code: list EVERY class that defines BOTH a "
            "__rich_console__ method AND a __rich_measure__ method in its own class body. Answer as lines of the form path/to/file.py:ClassName, nothing else.")
model = json.load(urllib.request.urlopen(urllib.request.Request(url + "/v1/models", headers={"Authorization": f"Bearer {token}"}), timeout=15))["data"][0]["id"]
body = {"model": model, "messages": [{"role": "user", "content": corpus + "\n\n" + question}], "max_tokens": 16000, "temperature": 0.7, "stream": True,
        "stream_options": {"include_usage": True}}
req = urllib.request.Request(url + "/v1/chat/completions", json.dumps(body).encode(), {"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
t0 = time.time(); first = None; text = ""; usage = {}; err = None
try:
    with urllib.request.urlopen(req, timeout=7200) as r:
        for raw in r:
            line = raw.decode().strip()
            if not line.startswith("data:") or line == "data: [DONE]": continue
            ev = json.loads(line[5:])
            if ev.get("usage"): usage = ev["usage"]
            for ch in ev.get("choices", []):
                piece = ch.get("delta", {}).get("content") or ""
                if piece and first is None: first = time.time()
                text += piece
except Exception as e:
    err = f"{type(e).__name__}: {getattr(e, 'read', lambda: str(e).encode())()[:500]}"
total = time.time() - t0
both = {x.split(":")[1] for x in KEY["both"]}
named = set(re.findall(r":\s*([A-Z][A-Za-z0-9_]+)", text))
res = {"config": cfg, "skip": SKIP, "lib_only": LIB, "model": model, "files": len(files), "chars": len(corpus), "usage": usage, "error": err,
       "prefill_s": round(first - t0, 1) if first else None, "total_s": round(total, 1),
       "found": sorted(named & both), "found_n": len(named & both), "of": len(both), "invented": sorted(named - both), "answer": text[:6000]}
(ROOT / f"runs/t6-{cfg}{'-lib' if LIB else ''}{'-no-' + '-'.join(SKIP) if SKIP else ''}.json").write_text(json.dumps(res, indent=1))
print(json.dumps({k: res[k] for k in ("config", "chars", "usage", "error", "prefill_s", "total_s", "found_n", "of", "invented")}, indent=1))
