# Ep 06 test set: five coding tasks, checks written before any run (2026-12-07)

Repo: https://github.com/python-humanize/humanize at commit `d16e635` (the parent of the PR #479 fix `318888d`).
Every run starts from a fresh copy of that commit. Same tool for every model: Claude Code, headless (`claude -p`),
only the model changes:

| Config | How | Model |
|---|---|---|
| gpu (3090) | Claude Code pointed at llama.cpp on a desktop with an RTX 3090 (24 GB) | Qwen4-35B-A3B UD-IQ4_XS, 524,288 ctx |
| mac | Claude Code pointed at oMLX on a MacBook Pro M5 Pro (48 GB) | Qwen4-35B-A3B oQ4e, 524,288 ctx (tuned 2026-12-08: MTP off, TurboQuant 4-bit KV) |
| Paid | plain `claude` (subscription) | Claude (current default) |

Logged per run: wall time, pass/fail per check, number of turns, tokens if reported, GPU watts (3090 via nvidia-smi).
The model never sees the `checks/` folder.

## T1 · Bug fix (real issue, PR #479)
**Prompt:** `naturaltime(datetime.datetime(9999, 12, 31))` raises OverflowError instead of returning a string like "7,995 years from now". `precisedelta(datetime.timedelta(days=-800_000))` fails the same way. Find the cause and fix it. Don't change the tests that already exist.
**Pass if:** `checks/t1_test.py` (the 3 regression cases added by the real PR #479) passes, AND the full original suite still passes.

## T2 · Refactor
**Prompt:** `naturaldelta` in `src/humanize/time.py` is one long function. Split it into smaller private helper functions so each piece is easier to read. Behavior must not change at all. Don't edit any test file.
**Pass if:** full suite passes, `git diff --stat tests/` is empty, and `naturaldelta`'s own body is at least 30% fewer lines than before (helpers don't count).

## T3 · Write tests
**Prompt:** Write thorough tests for `humanize.number.fractional` in a new file `tests/test_fractional_extra.py`. Cover normal values, whole numbers, negatives, values that round up, non-numeric input and infinity/NaN. All tests must pass against the current code.
**Pass if:** the new file passes on the original code, AND it fails on at least 2 of the 3 planted bugs in `checks/t3_mutants/` (each mutant is a copy of `number.py` with one bug: drops `abs()` for negatives, skips the `denominator == 1` fold, uses `limit_denominator(10)`).

## T4 · Explain code
**Prompt:** Without changing any files: if I call `precisedelta(delta, minimum_unit="hours", suppress=["hours"])`, which unit does it really use as the minimum, and why? Name the helper functions involved and what each one does.
**Answer key (3 points, one per fact):**
1. It falls back to **days**: `_suitable_minimum_unit` returns the next larger unit that isn't suppressed.
2. `_suppress_lower_units` adds every unit below the minimum (microseconds, milliseconds, seconds, minutes) to the suppressed set.
3. If no larger unit is free, `_suitable_minimum_unit` raises `ValueError`.
**Pass if:** 3/3. Partial scores are reported as-is.

## T5 · Small feature
**Prompt:** Add two optional keyword arguments to `humanize.lists.natural_list`: `conjunction` (default `"and"`) and `oxford_comma` (default `False`). With `conjunction="or"` the last two items join with "or". With `oxford_comma=True` and three or more items, put a comma before the conjunction. Keep the current output identical when the new arguments aren't used. Update the docstring.
**Pass if:** `checks/t5_test.py` (hidden acceptance tests) passes AND the full original suite passes.

## T6 · Long context (gpu vs mac, added after the five)
The whole `rich/` library code of Textualize/rich at commit `3a109cc` (100 files, 421,541 Qwen4 tokens) pasted into one prompt, no tools.
**Question:** list every class that defines both `__rich_console__` and `__rich_measure__` in its own class body.
**Answer key:** `longctx/rich_answer_key.json`, 18 classes, built with `ast`. Scored: found (of 18) and invented (named but wrong). Script: `t6_longctx.py`.

## Harder tasks (added 2026-12-07 after all three configs went 5/5; checks written before any run)
Repo: https://github.com/Textualize/rich (much bigger than humanize). Separate checkouts `rich-h1/`, `rich-h2/` at the commit before each real fix.

### H1 · Multi-file bug (real issue #3838, fix PR #3938, base 05ff9709)
**Prompt:** the issue text: when printing text with a background color and `soft_wrap=True`, the background color carries over onto the following line (no ANSI reset before the newline). Doesn't happen with `soft_wrap=False`. Repro: `console.print("soft wrap is on", style="blue on white", soft_wrap=True)` then `console.print("still has background color from previous line")`. Fix it; don't change existing tests.
**Pass if:** the PR's regression test `test_soft_wrap_styled` (hidden copy in `checks/h1_test.py`) passes AND the full suite passes. (The real fix touched `rich/console.py` and `rich/segment.py`; the model isn't told where.)

### H2 · Performance (real PR #4070, base fc41075a)
**Prompt:** `from rich.console import Console` is slow to import. Make it noticeably faster without changing any behavior or public API. Don't delete or weaken any test; if you move where a name is imported, you may update a test's import or monkeypatch target to match. (Changed before any model run, 2026-12-08: the real fix itself had to update two test imports.)
**Pass if:** full suite passes AND the median of 7 cold imports (`python -X importtime -c "from rich.console import Console"`, total cumulative µs of the top-level import) is at most 80% of the same measurement on the base commit, on the same machine. Reference: the real PR measured 78.1 ms → 52.2 ms (67%).
