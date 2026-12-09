# Paste ALL the docs into one prompt, then ask.  python3 paste.py "question"
import glob, os, sys, time, rag
docs = "marimo/docs"
whole = "\n\n".join(f"[{os.path.relpath(p, docs)}]\n{open(p).read()}" for p in sorted(glob.glob(docs + "/**/*.md", recursive=True)))
t0 = time.time()
r = rag.call(rag.CHAT, "generateContent", {"contents": [{"parts": [{"text": rag.PROMPT.format(context=whole, question=sys.argv[1])}]}]})
print("\nANSWER:", r["candidates"][0]["content"]["parts"][0]["text"])
print(f"\nSent {r['usageMetadata']['promptTokenCount']:,} tokens · {time.time() - t0:.1f} s")
