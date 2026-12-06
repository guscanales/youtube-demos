# One-time RAG setup: chunk + embed the whole docs set, timed, with token count.  SIZE=1000 OVERLAP=200 python3 setup_cost.py
import json, time, rag
chunks = rag.load()
texts = [t for _, t in chunks]
t0 = time.time(); rag.embed(texts); secs = time.time() - t0
tok = 0
for i in range(0, len(texts), 100):   # countTokens on the embedding model, batched to stay under the request size
    tok += rag.call(rag.EMBED, "countTokens", {"contents": [{"parts": [{"text": "\n".join(texts[i:i + 100])}]}]})["totalTokens"]
out = {"chunks": len(chunks), "chars": sum(map(len, texts)), "embed_seconds": round(secs, 1), "embed_tokens": tok}
print(out); json.dump(out, open(f"results/setup-s{rag.SIZE}-o{rag.OVERLAP}.json", "w"), indent=1)
