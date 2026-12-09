# Ask the model with no documents at all (answers from memory).  python3 nodocs.py "question"
import sys, rag
r = rag.call(rag.CHAT, "generateContent", {"contents": [{"parts": [{"text": sys.argv[1]}]}]})
print("\nANSWER:", r["candidates"][0]["content"]["parts"][0]["text"])
