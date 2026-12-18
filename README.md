# Enterprise Knowledge Worker

A local-first, full-stack Retrieval-Augmented Generation (RAG) application for querying internal company documents with source excerpts. Built with FastAPI, ChromaDB, Sentence Transformers, SQLite, and an OpenAI-compatible chat interface (Ollama by default; OpenAI optional).

> Portfolio project: use synthetic or public documents for demos. Do not upload confidential company data to an unapproved service. This starter is not yet a security-certified enterprise deployment.

## Features

- Upload and index PDF, DOCX, CSV, TXT, and Markdown files.
- Extract text, split into overlapping chunks, and create normalized sentence embeddings.
- Persist vectors in ChromaDB and document metadata/feedback in SQLite.
- Retrieve relevant passages and generate grounded answers with numbered source references.
- Switch between a local Ollama model and OpenAI through environment configuration.
- Delete documents and their vector chunks; prevent duplicate file uploads by SHA-256.
- Lightweight responsive web UI with document management, chat, citations, feedback, and basic metrics.
- Retrieval smoke-test script and unit tests for ingestion utilities.

## Architecture

```mermaid
flowchart TD
  U[User / Browser] --> UI[Web UI]
  UI --> API[FastAPI]
  API --> ING[Document extraction + chunking]
  ING --> EMB[Sentence Transformers embeddings]
  EMB --> VDB[(ChromaDB vector store)]
  API --> SQL[(SQLite metadata + feedback)]
  UI --> Q[Question]
  Q --> RET[Semantic retrieval]
  VDB --> RET
  RET --> CTX[Grounded context + source metadata]
  CTX --> LLM[Ollama or OpenAI-compatible API]
  LLM --> ANS[Answer + citations]
  ANS --> UI
```

## Requirements

- Python 3.11 recommended.
- 8 GB RAM minimum; 16 GB recommended for local embeddings.
- Ollama for local generation, or an OpenAI API key.
- Internet access for the initial Python packages and embedding model download.

## Quick start (macOS)

```bash
git clone https://github.com/BabelMandab/enterprise-knowledge-worker.git
cd enterprise-knowledge-worker
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

### Option A: local inference with Ollama

Start Ollama and make sure the model configured in `.env` is installed. For a better answer quality than a tiny 270M model, consider a suitable instruct model that fits your available memory, for example:

```bash
ollama pull llama3.2:3b
```

Set `LLM_PROVIDER=ollama` and `OLLAMA_MODEL=llama3.2:3b` in `.env`. Ollama must be reachable at `http://localhost:11434`.

### Option B: OpenAI

Set `LLM_PROVIDER=openai`, `OPENAI_API_KEY` and `OPENAI_MODEL` in `.env`. Keep `.env` private; never commit API keys.

### Run

```bash
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>. API docs: <http://127.0.0.1:8000/docs>.

The first run downloads the embedding model. Documents and Chroma data are stored under `./data/` and are ignored by Git.

## Tests

```bash
pytest -q
```

Retrieval smoke test after indexing documents:

```bash
python scripts/evaluate_retrieval.py
```

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/documents` | List indexed documents |
| POST | `/api/documents` | Upload and index a document (`multipart/form-data`, field `file`) |
| DELETE | `/api/documents/{id}` | Delete a document and its chunks |
| POST | `/api/chat` | Retrieve context and generate an answer |
| POST | `/api/feedback` | Save 1–5 rating and optional comment |
| GET | `/api/metrics` | Document and feedback counts |

## Example chat request

```bash
curl -X POST http://127.0.0.1:8000/api/chat \\
  -H 'Content-Type: application/json' \\
  -d '{"question":"What is the leave policy?","top_k":5}'
```

## Evaluation plan

Before claiming production readiness, create a representative question/answer set and measure:

- Retrieval: Recall@k, MRR or nDCG against labelled relevant chunks.
- Generation: answer correctness, faithfulness/groundedness, citation precision, and abstention when context is insufficient.
- Operations: p50/p95 latency, token usage, model/provider, error rate, and cost per answer.
- Robustness: scanned PDFs, empty files, duplicate files, unsupported formats, malformed inputs, and prompt-injection text inside documents.

The included `scripts/evaluate_retrieval.py` is a smoke test, not a statistically meaningful benchmark. Do not put unmeasured performance claims on a CV.

## Current limitations / next engineering steps

- Authentication, tenant isolation, document-level ACLs, audit logs, rate limiting, malware scanning, and encryption-at-rest are not implemented.
- Retrieval currently uses dense semantic search; hybrid BM25 + vector retrieval and reranking are planned extensions.
- PDF extraction is text-based; OCR for scanned PDFs is not included.
- No background job queue; large document ingestion runs in the request process.
- Feedback is stored but not yet connected to an automated evaluation pipeline.
- The UI is a lightweight single-page interface served by FastAPI; a separate React client can be added as a later milestone.
- Prompt-injection defenses and robust source-level access controls are required before use with sensitive enterprise data.

## Suggested development milestones

1. Foundation: repo, configuration, API skeleton, and health checks.
2. Ingestion: PDF/DOCX/CSV/TXT extraction, hashing, chunking.
3. Retrieval: embeddings, persistent vector store, top-k search.
4. Generation: Ollama/OpenAI provider abstraction and grounded citations.
5. Product UI: upload, chat, source inspection, feedback.
6. Quality: labelled retrieval set, answer faithfulness and citation evaluation.
7. Production hardening: authentication, ACLs, observability, rate limits, background jobs, deployment.

## License

MIT. See `LICENSE`.
