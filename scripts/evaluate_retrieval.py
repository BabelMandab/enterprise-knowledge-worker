"""Small manual retrieval smoke-test. Run after indexing at least one document."""
import json
from app.vector_store import search_chunks

QUESTIONS = [
    "What is the company's remote work policy?",
    "How do employees request annual leave?",
    "What is the product refund process?",
]

for question in QUESTIONS:
    print(f"\nQUESTION: {question}")
    try:
        results = search_chunks(question, top_k=3)
        print(json.dumps([
            {"source": r["metadata"]["filename"], "distance": round(float(r["distance"]), 4),
             "excerpt": r["text"][:220]} for r in results
        ], indent=2))
    except Exception as exc:
        print(f"Retrieval error: {exc}")
