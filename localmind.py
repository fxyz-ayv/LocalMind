"""Search local text documents and optionally answer with a local Ollama model."""
import argparse
from collections import Counter
import math
from pathlib import Path
import re
import json
from urllib.request import Request, urlopen


def tokens(text):
    return re.findall(r"\w+", text.casefold())


def chunks(root, size=120):
    root = Path(root)
    paths = [root] if root.is_file() else sorted(root.rglob("*"))
    result = []
    for path in paths:
        if not path.is_file() or path.suffix.lower() not in {".txt", ".md", ".rst"}:
            continue
        words = path.read_text(encoding="utf-8", errors="replace").split()
        for i in range(0, len(words), size):
            result.append((str(path), i // size + 1, " ".join(words[i:i+size])))
    return result


def search(records, query, limit=4):
    if not records:
        return []
    counts = [Counter(tokens(r[2])) for r in records]
    query_terms = set(tokens(query))
    df = Counter(term for count in counts for term in count)
    idf = {term: math.log((len(counts)+1)/(n+1))+1 for term, n in df.items()}
    qnorm = math.sqrt(sum(idf.get(t, 0)**2 for t in query_terms))
    if not qnorm:
        return []
    scored = []
    for record, count in zip(records, counts):
        norm = math.sqrt(sum((n*idf[t])**2 for t, n in count.items()))
        score = sum(count[t]*idf.get(t, 0)**2 for t in query_terms) / (norm*qnorm) if norm else 0
        if score:
            scored.append((score, record))
    return sorted(scored, key=lambda x: x[0], reverse=True)[:limit]


def answer(model, question, matches):
    context = "\n\n".join(f"[{p} chunk {i}] {text}" for _, (p, i, text) in matches)
    prompt = "Answer using only the excerpts. Cite source labels. If the answer is absent, say so.\n\n" + context + "\n\nQuestion: " + question
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
    req = Request("http://localhost:11434/api/generate", data=payload, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=180) as response:
        return json.load(response)["response"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", help="Text file or folder to search")
    parser.add_argument("query")
    parser.add_argument("--limit", type=int, default=4)
    parser.add_argument("--model", help="Optional model name already installed in Ollama")
    args = parser.parse_args()
    if not Path(args.folder).exists() or args.limit < 1:
        parser.error("Provide an existing path and a positive limit")
    matches = search(chunks(args.folder), args.query, args.limit)
    if not matches:
        print("No matching excerpts.")
        return
    for score, (path, index, text) in matches:
        print(f"\n{path} · chunk {index} · score {score:.3f}\n{text}")
    if args.model:
        try:
            print("\nAnswer\n" + answer(args.model, args.query, matches))
        except (OSError, ValueError, KeyError) as exc:
            parser.exit(1, f"Local model request failed: {exc}\n")


if __name__ == "__main__":
    main()
