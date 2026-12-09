"""Ep 06 harness: same tool (Claude Code, headless), three models, five tasks. Checks in checks/ are hidden from the model.

    python3 run.py [config ...]        configs: gpu mac paid  (default: all three, in parallel, tasks in order)
    python3 run.py grade               re-grade every finished run without re-running the model
    python3 run.py --tasks h1,h2 [config ...]   run only these tasks (h1/h2 = harder tasks on Textualize/rich)
    python3 run.py validate            check the hidden checks fail on the unfixed code (and H2 baseline timing)

Results: runs/<config>/<task>/{repo/, claude.json, result.json}; summary in runs/summary.json.
"""
import ast, json, os, shutil, subprocess, sys, threading, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRISTINE = ROOT / "humanize"
PY = PRISTINE / ".venv/bin/python"
RUNS = ROOT / "runs"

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
TIMEOUT = 25 * 60
TEST_CMD = f"PYTHONPATH=src {PY} -m pytest -q -p no:cacheprovider --ignore=tests/test_benchmarks.py"

PROMPTS = {
    "t1": "naturaltime(datetime.datetime(9999, 12, 31)) raises OverflowError instead of returning a string like \"7,995 years from now\". "
          "precisedelta(datetime.timedelta(days=-800_000)) fails the same way. Find the cause and fix it. Don't change the tests that already exist.",
    "t2": "naturaldelta in src/humanize/time.py is one long function. Split it into smaller private helper functions so each piece is easier to read. "
          "Behavior must not change at all. Don't edit any test file.",
    "t3": "Write thorough tests for humanize.number.fractional in a new file tests/test_fractional_extra.py. Cover normal values, whole numbers, negatives, "
          "values that round up, non-numeric input and infinity/NaN. All tests must pass against the current code. Don't change any file under src/.",
    "t4": "Without changing any files: if I call precisedelta(delta, minimum_unit=\"hours\", suppress=[\"hours\"]), which unit does it really use as the minimum, "
          "and why? Name the helper functions involved and what each one does.",
    "t5": "Add two optional keyword arguments to humanize.lists.natural_list: conjunction (default \"and\") and oxford_comma (default False). With conjunction=\"or\" "
          "the last two items join with \"or\". With oxford_comma=True and three or more items, put a comma before the conjunction. Keep the current output "
          "identical when the new arguments aren't used. Update the docstring.",
}
PROMPTS["h1"] = ("Bug report: when printing text with a background color and soft wrapping enabled, the background color carries over onto the following line. "
                 "An ANSI reset isn't being placed before the newline. It does not happen when soft_wrap=False. Repro:\n"
                 "from rich.console import Console\nconsole = Console()\nconsole.print(\"soft wrap is on\", style=\"blue on white\", soft_wrap=True)\n"
                 "console.print(\"still has background color from previous line\")\nFind the cause and fix it. Don't change the tests that already exist.")
PROMPTS["h2"] = ("`from rich.console import Console` is slow to import. Make that import noticeably faster without changing any behavior or public API. "
                 "Don't delete or weaken any test. If you move where a name is imported, you may update a test's import or monkeypatch target to match.")
SUFFIX = f"\n\nYou are in a Python repo (python-humanize). Run the tests with: {TEST_CMD}"
TASKS = ["t1", "t2", "t3", "t4", "t5"]
HARD = {"h1": ROOT / "rich-h1", "h2": ROOT / "rich-h2"}   # pristine checkouts at the commit before each real fix, each with its own .venv


def repo_of(task): return HARD.get(task, PRISTINE)
def py_of(task): return HARD[task] / ".venv/bin/python" if task in HARD else PY
def test_cmd(task):
    return f"PYTHONPATH=. {py_of(task)} -m pytest -q -p no:cacheprovider tests" if task in HARD else TEST_CMD
def suffix(task):
    return f"\n\nYou are in a Python repo (Textualize/rich). Run the tests with: {test_cmd(task)}" if task in HARD else SUFFIX


def import_ms(repo, py, n=7):   # median cumulative µs of the top-level rich.console import, as ms
    vals = []
    for _ in range(n):
        out = subprocess.run([str(py), "-X", "importtime", "-c", "from rich.console import Console"], cwd=repo, capture_output=True, text=True,
                             env={**os.environ, "PYTHONPATH": "."}).stderr
        for line in out.splitlines():
            parts = [x.strip() for x in line.split("|")]
            if len(parts) == 3 and parts[2] == "rich.console":
                vals.append(int(parts[1]) / 1000)
    vals.sort()
    return round(vals[len(vals) // 2], 1) if vals else None


def model_env(config):
    env = {**os.environ}
    if config == "paid":
        return env, "subscription default"
    url, token = (GPU_URL, GPU_TOKEN) if config == "gpu" else (MAC_URL, MAC_TOKEN)
    req = urllib.request.Request(url + "/v1/models", headers={"Authorization": f"Bearer {token}"})
    m = json.load(urllib.request.urlopen(req, timeout=15))["data"][0]
    model, ctx = m["id"], m.get("max_model_len") or m.get("meta", {}).get("n_ctx") or 200000
    env.update({"ANTHROPIC_BASE_URL": url, "ANTHROPIC_AUTH_TOKEN": token, "ANTHROPIC_API_KEY": "", "ANTHROPIC_MODEL": model,
                "ANTHROPIC_SMALL_FAST_MODEL": model, "ANTHROPIC_DEFAULT_OPUS_MODEL": model, "ANTHROPIC_DEFAULT_SONNET_MODEL": model,
                "ANTHROPIC_DEFAULT_HAIKU_MODEL": model, "CLAUDE_CODE_SUBAGENT_MODEL": model, "CLAUDE_CODE_MAX_CONTEXT_TOKENS": str(ctx),
                "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "CLAUDE_CODE_ATTRIBUTION_HEADER": "0", "API_TIMEOUT_MS": "3000000"})
    return env, f"{model} ({ctx} ctx)"


def sh(cmd, cwd, timeout=600):
    p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout + p.stderr)[-3000:]


def failing(repo, task):   # failing/erroring test ids + passed count (rich: compared against the unfixed checkout, which already has failures)
    out = subprocess.run(test_cmd(task) + " -rfE", shell=True, cwd=repo, capture_output=True, text=True, timeout=900).stdout
    import re
    bad = {l.split()[1] for l in out.splitlines() if l.startswith(("FAILED ", "ERROR "))}
    last = (out.strip().splitlines() or [""])[-1]
    m = re.search(r"(\d+) passed", last)
    return bad, last, int(m.group(1)) if m else 0, out


_BASE_FAIL = {}
def suite(repo, task=None):
    if task in HARD:   # pass = no test fails that didn't already fail on the unfixed code
        if task not in _BASE_FAIL:
            tmp = RUNS / f".base-{task}"; shutil.rmtree(tmp, ignore_errors=True)
            shutil.copytree(repo_of(task), tmp, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
            b = failing(tmp, task); _BASE_FAIL[task] = (b[0], b[2]); shutil.rmtree(tmp, ignore_errors=True)
        now, last, passed, _ = failing(repo, task)
        new = sorted(now - _BASE_FAIL[task][0])
        ok = not new and passed >= _BASE_FAIL[task][1]   # no new failures/errors AND no tests lost (a collection error passes nothing)
        return ok, f"{last} · new failures/errors: {new[:5]} · passed {passed} vs base {_BASE_FAIL[task][1]}"
    code, out = sh(test_cmd(task) if task else TEST_CMD, repo)
    return code == 0, out.strip().splitlines()[-1] if out.strip() else ""


def body_lines(path, name):
    for node in ast.walk(ast.parse(Path(path).read_text())):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            first = node.body[1] if isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant) else node.body[0]
            return node.end_lineno - first.lineno + 1   # body without the docstring
    return None


def grade(task, repo):
    r = {}
    if task in ("t1", "t5"):
        hidden = ROOT / "checks" / f"{task}_test.py"
        code, out = sh(f"PYTHONPATH=src {PY} -m pytest -q -p no:cacheprovider {hidden}", repo)
        r["hidden_tests"] = code == 0; r["hidden_out"] = out.strip().splitlines()[-1] if out.strip() else ""
        r["suite"], r["suite_out"] = suite(repo)
        r["pass"] = r["hidden_tests"] and r["suite"]
    elif task == "t2":
        r["suite"], r["suite_out"] = suite(repo)
        r["tests_untouched"] = sh("git diff --stat -- tests/", repo)[1].strip() == ""
        before, after = body_lines(PRISTINE / "src/humanize/time.py", "naturaldelta"), body_lines(repo / "src/humanize/time.py", "naturaldelta")
        r["body_lines"] = [before, after]
        r["shorter_30pct"] = bool(after) and after <= 0.7 * before
        r["pass"] = r["suite"] and r["tests_untouched"] and r["shorter_30pct"]
    elif task == "t3":
        new = repo / "tests/test_fractional_extra.py"
        r["file"] = new.exists()
        if new.exists():
            tmp = RUNS / ".t3tmp"; shutil.rmtree(tmp, ignore_errors=True)
            shutil.copytree(PRISTINE, tmp, ignore=shutil.ignore_patterns(".venv", ".git", "__pycache__"))
            shutil.copy(new, tmp / "tests/test_fractional_extra.py")
            code, out = sh(f"PYTHONPATH=src {PY} -m pytest -q -p no:cacheprovider tests/test_fractional_extra.py", tmp)
            r["passes_on_original"] = code == 0; r["orig_out"] = out.strip().splitlines()[-1] if out.strip() else ""
            caught = {}
            for m in sorted((ROOT / "checks/t3_mutants").glob("*.py")):
                shutil.copy(m, tmp / "src/humanize/number.py")
                caught[m.stem] = sh(f"PYTHONPATH=src {PY} -m pytest -q -p no:cacheprovider -x tests/test_fractional_extra.py", tmp)[0] != 0
            r["mutants_caught"] = caught
            r["src_untouched"] = sh("git diff --stat -- src/", repo)[1].strip() == ""
            shutil.rmtree(tmp, ignore_errors=True)
            r["pass"] = r["passes_on_original"] and sum(caught.values()) >= 2
        else:
            r["pass"] = False
    elif task == "h1":
        code, out = sh(f"PYTHONPATH=. {py_of(task)} -m pytest -q -p no:cacheprovider {ROOT / 'checks/h1_test.py'}", repo)
        r["hidden_tests"] = code == 0; r["hidden_out"] = out.strip().splitlines()[-1] if out.strip() else ""
        r["suite"], r["suite_out"] = suite(repo, task)
        r["pass"] = r["hidden_tests"] and r["suite"]
    elif task == "h2":
        r["suite"], r["suite_out"] = suite(repo, task)
        base, new = import_ms(HARD["h2"], py_of(task)), import_ms(repo, py_of(task))
        r["import_ms"] = [base, new]; r["ratio"] = round(new / base, 2) if base and new else None
        r["faster_20pct"] = bool(r["ratio"]) and r["ratio"] <= 0.8
        r["pass"] = r["suite"] and r["faster_20pct"]
    elif task == "t4":
        r["files_untouched"] = sh("git status --short -- src tests", repo)[1].strip() == ""
        r["pass"] = None   # graded by hand against the 3-fact key in TASKS.md
    return r


class Watts(threading.Thread):   # 3090 power while the model works (nvidia-smi over ssh, every 2 s)
    def __init__(self):
        super().__init__(daemon=True); self.samples, self.stop = [], threading.Event()
    def run(self):
        q = "nvidia-smi --query-gpu=power.draw --format=csv,noheader,nounits -lms 2000"   # GPU_SSH=host reads it over ssh, else locally
        p = subprocess.Popen(["ssh", os.environ["GPU_SSH"], q] if os.environ.get("GPU_SSH") else q.split(), stdout=subprocess.PIPE, text=True)
        for line in p.stdout:
            if self.stop.is_set(): break
            try: self.samples.append(float(line))
            except ValueError: pass
        p.terminate()


def run_one(config, task):
    d = RUNS / config / task; repo = d / "repo"
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    shutil.copytree(repo_of(task), repo, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
    env, model = model_env(config)
    w = Watts() if config == "gpu" else None
    if w: w.start()
    t0 = time.time()
    cmd = ["claude", "-p", PROMPTS[task] + suffix(task), "--output-format", "json", "--permission-mode", "acceptEdits",
           "--allowedTools", "Read,Edit,Write,Glob,Grep,Bash"]
    try:
        p = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=TIMEOUT)
        out, timed_out = p.stdout, False
    except subprocess.TimeoutExpired as e:
        out, timed_out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), True
    secs = round(time.time() - t0, 1)
    if w: w.stop.set()
    (d / "claude.json").write_text(out or "")
    try: cj = json.loads(out)
    except Exception: cj = {}
    res = {"config": config, "task": task, "model": model, "seconds": secs, "timed_out": timed_out,
           "turns": cj.get("num_turns"), "cost_usd": cj.get("total_cost_usd"), "usage": cj.get("usage"), "answer": (cj.get("result") or "")[:4000]}
    if w and w.samples:
        res["gpu_w_avg"], res["gpu_w_max"] = round(sum(w.samples) / len(w.samples), 1), max(w.samples)
        res["gpu_wh"] = round(res["gpu_w_avg"] * secs / 3600, 2)
    res["checks"] = grade(task, repo)
    (d / "result.json").write_text(json.dumps(res, indent=1))
    print(f"[{config}] {task}: pass={res['checks'].get('pass')} {secs}s turns={res['turns']}", flush=True)
    return res


def summary():
    rows = [json.loads(p.read_text()) for p in sorted(RUNS.glob("*/*/result.json"))]
    (RUNS / "summary.json").write_text(json.dumps([{k: r[k] for k in r if k not in ("answer", "usage")} for r in rows], indent=1))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["grade"]:
        for p in sorted(RUNS.glob("*/*/result.json")):
            r = json.loads(p.read_text()); r["checks"] = grade(r["task"], p.parent / "repo"); p.write_text(json.dumps(r, indent=1))
            print(r["config"], r["task"], r["checks"].get("pass"))
        summary(); sys.exit()
    if args == ["validate"]:
        for t in ("h1", "h2"):
            tmp = RUNS / f".validate-{t}"; shutil.rmtree(tmp, ignore_errors=True)
            shutil.copytree(repo_of(t), tmp, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
            print(t, "on unfixed code:", json.dumps(grade(t, tmp)), flush=True)
            fix = {"h1": "3286095ff8b70e093dbbc4136ff7ba7d51944bec", "h2": "7f40063da781f4990d21423f23f7ccb3165ce0bd"}[t]
            files = subprocess.run(f"git diff --name-only {fix}~1 {fix} -- rich tests", shell=True, cwd=tmp, capture_output=True, text=True).stdout.split()
            for f in files:
                (tmp / f).write_text(subprocess.run(f"git show {fix}:{f}", shell=True, cwd=tmp, capture_output=True, text=True).stdout)
            print(t, "with the real fix:", json.dumps(grade(t, tmp)), flush=True); shutil.rmtree(tmp, ignore_errors=True)
        sys.exit()
    if args == ["failures"]:
        for t in ("h1", "h2"):
            tmp = RUNS / f".fail-{t}"; shutil.rmtree(tmp, ignore_errors=True)
            shutil.copytree(repo_of(t), tmp, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
            f, last, _, _ = failing(tmp, t); print(t, last, *sorted(f), sep="\n  ", flush=True); shutil.rmtree(tmp, ignore_errors=True)
        sys.exit()
    tasks = TASKS
    if args and args[0] == "--tasks":
        tasks, args = args[1].split(","), args[2:]
    configs = args or ["gpu", "mac", "paid"]
    bad = [c for c in configs if c not in ("gpu", "mac", "paid")] + [t for t in tasks if t not in PROMPTS]
    if bad: sys.exit(f"unknown config/task: {bad}")
    threads = [threading.Thread(target=lambda c=c: [run_one(c, t) for t in tasks]) for c in configs]
    [t.start() for t in threads]; [t.join() for t in threads]
    summary()
