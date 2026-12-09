"""oMLX context sweep: biggest prompt the Mac finishes reliably.
    python3 omlx_sweep.py 200000 260000 320000      (target prompt sizes in tokens, run in order)
Each run: rich source text cut to ~N tokens with a random 8-character code hidden in the middle; the model must return the code.
Logs pass/fail, prompt tokens, seconds, and the peak memory oMLX logged during the run. Results appended to runs/omlx_sweep.jsonl."""
import json, os, random, re, string, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "longctx/rich"
LOG = Path.home() / ".omlx/logs/server.log"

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
URL, TOKEN = MAC_URL, MAC_TOKEN
CHARS_PER_TOKEN = 2.80   # measured on this corpus: 1,181,810 chars = 421,541 Qwen4 tokens

files = sorted(p for p in REPO.rglob("*") if p.suffix in (".py", ".md", ".rst") and ".git" not in p.parts)
full = "\n\n".join(f"===== FILE: {p.relative_to(REPO)} =====\n{p.read_text(errors='ignore')}" for p in files)
model = json.load(urllib.request.urlopen(urllib.request.Request(URL + "/v1/models", headers={"Authorization": f"Bearer {TOKEN}"}), timeout=15))["data"][0]["id"]


def peak_gb(since):
    peak = 0.0
    for line in LOG.read_text(errors="ignore").splitlines():
        if line[:19] < since: continue
        for m in re.finditer(r"(?:usage|Prefill above max_bytes at \d+ tokens:) ([\d.]+)GB", line):
            peak = max(peak, float(m.group(1)))
    return peak or None


for target in map(int, sys.argv[1:]):
    code = "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
    text = full[: int(target * CHARS_PER_TOKEN)]
    mid = len(text) // 2
    text = text[:mid] + f"\n# NOTE: the secret release code is {code}. Remember it.\n" + text[mid:]
    q = "\n\nWhat is the secret release code mentioned in a NOTE comment somewhere above? Reply with the code only."
    body = {"model": model, "messages": [{"role": "user", "content": text + q}], "max_tokens": 2000, "stream": False}
    since = time.strftime("%Y-%m-%d %H:%M:%S"); t0 = time.time(); err = None; out = ""; usage = {}
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(),
                                                                    {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}), timeout=7200))
        out = r["choices"][0]["message"].get("content") or ""; usage = r.get("usage", {})
    except Exception as e:
        err = f"{type(e).__name__}: {getattr(e, 'read', lambda: str(e).encode())()[:300]}"
    res = {"target": target, "prompt_tokens": usage.get("prompt_tokens"), "pass": code in out, "seconds": round(time.time() - t0, 1),
           "peak_gb": peak_gb(since), "error": err, "answer": out[:200], "time": since}
    with open(ROOT / "runs/omlx_sweep.jsonl", "a") as f: f.write(json.dumps(res) + "\n")
    print(json.dumps(res), flush=True)
    if not res["pass"]: break   # stop at the first failure: bigger won't fit either
