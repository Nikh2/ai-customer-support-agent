import os, re
from app.config import DOCS_DIR

def load_documents():
    docs = []
    if not os.path.isdir(DOCS_DIR):
        return docs
    for name in os.listdir(DOCS_DIR):
        if name.lower().endswith((".txt", ".md")):
            path = os.path.join(DOCS_DIR, name)
            with open(path, "r", encoding="utf-8") as f:
                docs.append((name, f.read()))
    return docs

def chunk_text(text, size=700, overlap=100):
    words = text.split()
    chunks = []
    step = max(1, size - overlap)
    for start in range(0, len(words), step):
        chunk = " ".join(words[start:start+size])
        if chunk:
            chunks.append(chunk)
    return chunks

def retrieve(query, top_k=3):
    # Lightweight lexical retrieval for an easy-to-run starter.
    # Replace with embeddings + a vector database for production.
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    results = []
    for filename, content in load_documents():
        for index, chunk in enumerate(chunk_text(content)):
            words = set(re.findall(r"[a-z0-9]+", chunk.lower()))
            score = len(terms & words) / max(1, len(terms))
            if score:
                results.append((score, filename, index, chunk))
    results.sort(reverse=True, key=lambda row: row[0])
    return results[:top_k]
