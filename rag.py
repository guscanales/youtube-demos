# RAG in one file: load docs, chunk, embed, search, answer.  (on-camera script)
import glob, json, math, os, urllib.request

KEY = os.environ["GEMINI_API_KEY"]
API = "https://generativelanguage.googleapis.com/v1beta/models/"
EMBED, CHAT = "gemini-embedding-2", "gemini-3.8-flash"
SIZE, OVERLAP, TOP_K = int(os.getenv("SIZE", 1000)), int(os.getenv("OVERLAP", 0)), int(os.getenv("TOP_K", 4))

def call(model, method, body):
    req = urllib.request.Request(API + model + ":" + method, json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "x-goog-api-key": KEY})
    return json.load(urllib.request.urlopen(req, timeout=120))

def embed(texts):
    out = []
    for i in range(0, len(texts), 100):
        reqs = [{"model": "models/" + EMBED, "content": {"parts": [{"text": t}]}} for t in texts[i:i + 100]]
        out += [e["values"] for e in call(EMBED, "batchEmbedContents", {"requests": reqs})["embeddings"]]
    return out

def chunk(text, size=SIZE, overlap=OVERLAP):
    return [text[i:i + size] for i in range(0, len(text), size - overlap)]

def cosine(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))

def load(docs="marimo/docs"):
    chunks = []
    for path in sorted(glob.glob(docs + "/**/*.md", recursive=True)):
        chunks += [(os.path.relpath(path, docs), c) for c in chunk(open(path).read())]
    return chunks

def search(question, chunks, vectors, k=TOP_K):
    q = embed([question])[0]
    return sorted(zip(chunks, vectors), key=lambda cv: -cosine(q, cv[1]))[:k]

PROMPT = os.getenv("PROMPT", "Answer the question using this documentation.\n\n{context}\n\nQuestion: {question}")

def answer(question, hits):
    context = "\n\n---\n\n".join(f"[{src}]\n{text}" for (src, text), _ in hits)
    body = {"contents": [{"parts": [{"text": PROMPT.format(context=context, question=question)}]}]}
    return call(CHAT, "generateContent", body)["candidates"][0]["content"]["parts"][0]["text"]

if __name__ == "__main__":
    import sys
    chunks = load()
    vectors = embed([text for _, text in chunks])
    hits = search(sys.argv[1], chunks, vectors)
    for (src, text), _ in hits:
        print("RETRIEVED:", src, "|", text[:80].replace("\n", " "))
    print("\nANSWER:", answer(sys.argv[1], hits))
