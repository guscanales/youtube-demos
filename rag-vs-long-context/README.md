# RAG vs long context vs fine-tuning

The code and test set from the video [RAG vs Long Context vs Fine-Tuning: I Tested All Three on the Same Docs](https://youtu.be/DWfFnlMoshQ).

Fifteen questions about the [marimo](https://github.com/marimo-team/marimo) docs (232 markdown files), each with the right answer and the exact sentence that proves it. Three ways to answer them:

| Approach | Score | Input tokens per question | Time per answer |
|---|---|---|---|
| No docs (model memory) | 1 to 5 of 15, never says "I don't know" | ~30 | ~25 s (it thinks a lot) |
| Paste all the docs | 15 of 15 | ~194,000 | 8.5 s |
| RAG, 1,000-char chunks, 200 overlap, top 8 | 15 of 15 | ~2,000 | 4 s |

Models: `gemini-embedding-2` and `gemini-3.8-flash`. Every number comes from the files in `results/`.

## Files

- `rag.py`: the whole RAG in one file, standard library only. Load, chunk, embed, search, answer.
- `questions.json`: the 15 questions, answers and source quotes (7 simple facts, 3 buried details, 3 look-alike pages, 2 two-part answers).
- `eval.py`: scores every answer RIGHT / WRONG / I DON'T KNOW with a judge call, checks whether the source passage was retrieved, and records tokens and seconds.
- `nodocs.py`, `paste.py`: ask one question with no docs, or with every doc pasted in.
- `setup_cost.py`: times the one-time embedding of the whole docs set.
- `results/`: every run from the video.

## Run it

```bash
git clone https://github.com/marimo-team/marimo.git
git -C marimo checkout 018619a        # the docs version the video used
export GEMINI_API_KEY=...             # free key from aistudio.google.com

python3 nodocs.py "Which flag makes a session snapshot export stop as soon as a notebook fails?"
SIZE=1000 OVERLAP=200 TOP_K=8 python3 rag.py "Which flag makes a session snapshot export stop as soon as a notebook fails?"
SIZE=1000 OVERLAP=200 TOP_K=8 python3 eval.py rag
```

Settings come from the environment: `SIZE` (chunk characters), `OVERLAP`, `TOP_K`, and `PROMPT`. `eval.py` modes: `rag` (default), `nocontext`, `fulldoc`. Add `WORKERS=5` to run questions in parallel.

To test it on your own documents, point `load()` in `rag.py` at your folder and write your own `questions.json` before you change any setting.

## What moved the score

From the baseline (1,000-char chunks, no overlap, top 4: 13 of 15), one change at a time:

- Chunk size: 300 chars → 12, 3,000 chars → 11. Small chunks cut answers in half; big ones bury small details.
- Chunks pasted in: top 2 → 11, top 8 → 14.
- 200 characters of overlap: 14.
- All three together: 15 of 15.

Prices change. At the Gemini Flash price on 2026-12-02, a thousand questions cost about $146 pasting everything and about $2.45 with RAG.

MIT license.
