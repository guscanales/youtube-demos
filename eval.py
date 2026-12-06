# Scores rag.py on questions.json.  Modes: rag (default), nocontext, fulldoc.
# Usage: SIZE=1000 OVERLAP=0 TOP_K=4 python3 eval.py [mode] [label]
import json, os, sys, time
import rag

MODE = sys.argv[1] if len(sys.argv) > 1 else "rag"
LABEL = sys.argv[2] if len(sys.argv) > 2 else f"{MODE}-s{rag.SIZE}-o{rag.OVERLAP}-k{rag.TOP_K}"
DOCS = "marimo/docs"
QS = json.load(open("questions.json"))

JUDGE = """You grade answers about software documentation.
Question: {q}
Correct answer (from the docs): {gold}
Model's answer: {ans}

Reply with exactly one word:
RIGHT if the model's answer gives the correct answer (extra detail is fine),
IDK if the model says it does not know or the docs don't say, without a wrong claim,
WRONG otherwise (a different or invented answer)."""

USAGE = {}   # question id -> tokens and seconds of the answer call (judge calls are not counted)

def generate(text, meter=None):
    for attempt in range(5):
        try:
            t0 = time.time()
            r = rag.call(rag.CHAT, "generateContent", {"contents": [{"parts": [{"text": text}]}]})
            if meter is not None:
                u = r.get("usageMetadata", {})
                USAGE[meter] = {"seconds": round(time.time() - t0, 2), "in_tokens": u.get("promptTokenCount", 0),
                                "out_tokens": u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0), "in_chars": len(text)}
            return r["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception as e:
            err = getattr(e, "read", lambda: str(e).encode())()[:200]
            time.sleep(5 * 2 ** attempt)
    print("API failed:", err, file=sys.stderr)
    return "ERROR"

def vectors_for(chunks):
    os.makedirs(".cache", exist_ok=True)
    path = f".cache/emb-{rag.SIZE}-{rag.OVERLAP}.json"
    if os.path.exists(path):
        return json.load(open(path))
    vecs = rag.embed([text for _, text in chunks])
    json.dump(vecs, open(path, "w"))
    return vecs

def spans(q):
    out = []
    for qk, fk in (("quote", "source_file"), ("quote_2", "source_file_2")):
        if q.get(qk):
            text = open(f"{DOCS}/{q[fk]}").read()
            start = text.find(q[qk])
            out.append((q[fk], start, start + len(q[qk])))
    return out

def found(hits, q):
    """How many of the question's gold passages overlap a retrieved chunk."""
    got = 0
    for f, s, e in spans(q):
        for (src, chunk), _ in hits:
            if src != f:
                continue
            off = open(f"{DOCS}/{src}").read().find(chunk)
            if off < e and off + len(chunk) > s:
                got += 1
                break
    return got

def main():
    rows = []
    if MODE == "rag":
        chunks = rag.load(DOCS)
        vecs = vectors_for(chunks)
        print(f"{len(chunks)} chunks, size {rag.SIZE}, overlap {rag.OVERLAP}, top {rag.TOP_K}")
    elif MODE == "fulldoc":
        import glob
        whole = "\n\n".join(f"[{os.path.relpath(p, DOCS)}]\n{open(p).read()}"
                            for p in sorted(glob.glob(DOCS + "/**/*.md", recursive=True)))
    def run(q):
        retrieved, need = None, len(spans(q))
        if MODE == "nocontext":
            ans = generate("Answer this question about the marimo Python notebook.\n\nQuestion: " + q["question"], q["id"])
        elif MODE == "fulldoc":
            ans = generate(rag.PROMPT.format(context=whole, question=q["question"]), q["id"])
        else:
            t0 = time.time()
            hits = rag.search(q["question"], chunks, vecs)
            USAGE[q["id"] + "-search"] = round(time.time() - t0, 2)
            retrieved = found(hits, q)
            context = "\n\n---\n\n".join(f"[{src}]\n{text}" for (src, text), _ in hits)
            ans = generate(rag.PROMPT.format(context=context, question=q["question"]), q["id"])  # same as rag.answer, with retries
        if ans == "ERROR":
            return {"id": q["id"], "type": q["type"], "grade": "ERROR", "retrieved": retrieved, "needed": need, "answer": ans}
        grade = generate(JUDGE.format(q=q["question"], gold=q["answer"], ans=ans)).split()[0].strip(".").upper()
        return {"id": q["id"], "type": q["type"], "grade": grade, "retrieved": retrieved,
                "needed": need, "answer": ans}
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(int(os.getenv("WORKERS", 5))) as pool:
        rows = list(pool.map(run, QS))
    for r in rows:
        ret = "" if r["retrieved"] is None else f"  passage {r['retrieved']}/{r['needed']}"
        print(f"{r['id']} {r['type']:<15} {r['grade']:<6}{ret}")
    score = sum(r["grade"] == "RIGHT" for r in rows)
    idk = sum(r["grade"] == "IDK" for r in rows)
    errs = sum(r["grade"] == "ERROR" for r in rows)
    print(f"\n{LABEL}: {score}/15 right, {15 - score - idk - errs} wrong or made up, {idk} I don't know, {errs} API errors")
    for r in rows:
        r.update(USAGE.get(r["id"], {}))
        if r["id"] + "-search" in USAGE: r["search_seconds"] = USAGE[r["id"] + "-search"]
    m = [r for r in rows if "in_tokens" in r]
    if m:
        avg = lambda k: sum(r.get(k, 0) for r in m) / len(m)
        print(f"per question: {avg('in_tokens'):,.0f} input tokens, {avg('out_tokens'):,.0f} output tokens, {avg('seconds') + avg('search_seconds'):.1f} s")
    os.makedirs("results", exist_ok=True)
    json.dump({"label": LABEL, "mode": MODE, "size": rag.SIZE, "overlap": rag.OVERLAP, "top_k": rag.TOP_K,
               "prompt": rag.PROMPT, "rows": rows}, open(f"results/{LABEL}.json", "w"), indent=1)

if __name__ == "__main__":
    main()
