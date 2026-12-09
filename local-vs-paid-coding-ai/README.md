# Free local model vs paid coding AI

The test harness and every result from the video *Can a free open model replace a paid coding AI?*

Same tool for every run, Claude Code in headless mode (`claude -p`). Only the model behind it changes:

| Config | Hardware | Model |
|---|---|---|
| `gpu` | Desktop, RTX 3090 (24 GB), llama.cpp | Qwen4-35B-A3B UD-IQ4_XS, 524,288 context |
| `mac` | MacBook Pro M5 Pro (48 GB), oMLX | Qwen4-35B-A3B oQ4e, 524,288 context after tuning |
| `paid` | Claude subscription | Claude (default model) |

Every task comes from a real open source project, rewound to the commit before the real fix. The tasks and their checks were written before the first run (`TASKS.md`), and the model never sees `checks/`.

## Results

| Task | gpu | mac | paid |
|---|---|---|---|
| T1 bug fix (humanize #479) | pass | pass | pass |
| T2 refactor | pass | pass | pass |
| T3 write tests (must catch 2 of 3 planted bugs) | pass, 3/3 | pass, 3/3 | pass, 3/3 |
| T4 explain code (3-point key) | pass, 3/3 | pass, 3/3 | pass, 3/3 |
| T5 small feature | pass | pass | pass |
| Time for T1 to T5 | 5 min 33 s | 10 min 25 s | 3 min 49 s |
| H1 two-file bug (rich #3838) | pass, 3 min 25 s | pass, 6 min 21 s | pass, 58 s |
| H2 faster `import rich.console` (rich #4070) | pass, 12 min 35 s, 0.62× | **timed out** at 25 min | pass, 1 min 57 s, 0.51× |
| **Total** | **7/7** | **6/7** | **7/7** |

rich's own test suite already fails 7 tests at these commits (syntax and card rendering), so for H1 and H2 a run passes only if it adds no new failures or errors and loses no passing tests.

The real H2 fix by the rich team got the import to 0.60× of the original time. To pass, a run needs 0.80× or less with no test broken.

Energy on the 3090 for all seven tasks: about 137 Wh (about 2 cents at 16¢/kWh). Claude Code's reported API-equivalent cost for the paid runs: about $4.54.

### Long context (T6)

The whole `rich/` library (421,541 tokens) in one prompt, with a question that needs every file: which classes define both `__rich_console__` and `__rich_measure__` (answer: 18).

| Setup | Result |
|---|---|
| gpu, llama.cpp, 4-bit KV cache | 18/18, 0 invented, 6 min 23 s |
| mac, oMLX defaults | out of memory at about 245K tokens |
| mac, oMLX + chunked prefill + 4-bit KV (MTP still on) | reached 99% of the prompt, then out of memory |
| mac, oMLX + chunked prefill + 4-bit KV + **MTP off** | 18/18, 0 invented, 5 min 17 s (cold, no prefix cache) |
| mac, llama.cpp with the gpu config's exact flags | 18/18, but 4 h 4 min |

The catch on the Mac: oMLX's TurboQuant 4-bit KV cache silently stays off while Lightning MTP is on. With MTP off, a hidden-code retrieval test passed at 526,628 tokens (peak 35.2 GB) and failed at about 620K. The cost is generation speed, about 75 tokens/s instead of about 95. `omlx_sweep.py` runs that size sweep.

Note: the Mac's T1 to T5 runs used the original oMLX settings (MTP on). H1, H2 and the final T6 run used the tuned settings.

## Files

- `TASKS.md`: every prompt and pass rule, written before the runs.
- `run.py`: runs the tasks on one or more configs in parallel and grades them. `checks/`: the hidden tests and the planted bugs for T3.
- `t6_longctx.py`, `longctx/rich_answer_key.json`: the long-context test and its answer key.
- `omlx_sweep.py`: finds the biggest prompt your Mac actually finishes.
- `servers/llama-server.sh`: the llama.cpp flags that fit 512K tokens of context in 24 GB.
- `runs/`: every result from the video. `runs/summary.json` has all 21 task runs.

## Run it

```bash
./setup.sh                 # clones humanize and rich at the right commits, builds the venvs
python3 run.py validate    # the hidden checks must fail on the unfixed code and pass on the real fixes
```

Point the local configs at your servers with a `local.env` file (gitignored) or environment variables:

```
GPU_URL=http://192.168.1.50:8080   # llama.cpp server (servers/llama-server.sh, HOST=0.0.0.0 to reach it from another machine)
GPU_SSH=my-gpu-box                 # optional: read nvidia-smi watts over ssh, otherwise read locally
MAC_URL=http://127.0.0.1:8000      # oMLX (or any OpenAI and Anthropic compatible server)
MAC_TOKEN=your-omlx-api-key
```

Then:

```bash
python3 run.py gpu mac paid              # T1 to T5 on all three configs
python3 run.py --tasks h1,h2 gpu         # just the harder tasks on one config
python3 run.py grade                     # re-grade finished runs without calling a model
T6_LIB=1 T6_NONCE=1 python3 t6_longctx.py gpu
python3 omlx_sweep.py 300000 420000 520000
```

The `paid` config uses whatever Claude Code account is logged in. Each task has a 25-minute limit.

Caveats: one run per task, and Claude Code is built around Claude, so the paid model plays at home.

## License

MIT
