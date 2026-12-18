from functools import lru_cache
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from app.config import get_settings


@lru_cache
def get_embedder():
    return SentenceTransformer(get_settings().embedding_model)


@lru_cache
def get_collection():
    settings = get_settings()
    Path(settings.chroma_path).mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=settings.chroma_path)
    return client.get_or_create_collection(
        name="company_knowledge",
        metadata={"hnsw:space": "cosine"},
    )


def add_chunks(document_id: int, filename: str, chunks: list[str]) -> None:
    if not chunks:
        return
    embedder, collection = get_embedder(), get_collection()
    ids = [f"doc-{document_id}-chunk-{i}" for i in range(len(chunks))]
    embeddings = embedder.encode(chunks, normalize_embeddings=True).tolist()
    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[{"document_id": document_id, "filename": filename, "chunk_index": i} for i in range(len(chunks))],
    )


def delete_document_chunks(document_id: int) -> None:
    collection = get_collection()
    collection.delete(where={"document_id": document_id})


def search_chunks(query: str, top_k: int):
    embedder, collection = get_embedder(), get_collection()
    if collection.count() == 0:
        return []
    embedding = embedder.encode([query], normalize_embeddings=True).tolist()
    result = collection.query(query_embeddings=embedding, n_results=min(top_k, collection.count()))
    rows = []
    for i, text in enumerate(result.get("documents", [[]])[0]):
        rows.append({
            "text": text,
            "metadata": result.get("metadatas", [[]])[0][i],
            "id": result.get("ids", [[]])[0][i],
            "distance": result.get("distances", [[]])[0][i],
        })
    return rows
