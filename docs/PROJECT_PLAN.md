# Engineering Plan

## Product objective
Help an employee ask natural-language questions over an approved internal knowledge base and receive concise, source-grounded answers.

## Primary user journey
1. An authorised user uploads a supported document.
2. The ingestion service extracts text, validates it, hashes it, and creates overlapping chunks.
3. The embedding model encodes each chunk; ChromaDB persists vectors and source metadata.
4. The user asks a question.
5. The retriever selects the top-k semantically similar chunks.
6. The LLM receives a system instruction, question, and retrieved context.
7. The UI displays the answer and retrieved source excerpts.
8. The user can rate the answer; feedback is persisted for future evaluation.

## Key design decisions
- Local-first inference via Ollama by default; OpenAI-compatible provider is optional.
- SQLite stores document metadata and feedback; ChromaDB stores vectors.
- Embeddings are normalised and Chroma uses cosine distance.
- The model is explicitly instructed to abstain when evidence is missing.
- The UI shows retrieved passages so users can inspect evidence rather than treating generated text as authoritative.

## Risks and mitigations
- Hallucinations: require context-grounded answers, abstention instruction, source excerpts, and a labelled evaluation set.
- Prompt injection in documents: treat retrieved text as untrusted data; add explicit prompt-injection tests and stronger isolation before production.
- Data leakage: local inference by default; do not use confidential data with external providers without approval.
- Access control: current demo has no authentication or per-document ACLs; do not expose publicly with sensitive documents.
- Poor extraction: scanned PDFs require OCR; validate extracted text before indexing.

## Definition of done for a production pilot
- Authentication and role-based access controls.
- Tenant/document-level permissions enforced at retrieval time.
- Audit logs and deletion verification.
- Hybrid retrieval plus reranking benchmarked on domain questions.
- Citation precision and faithfulness evaluation with acceptance thresholds.
- Rate limiting, upload size limits, malware scanning, observability, backups, and deployment runbook.
