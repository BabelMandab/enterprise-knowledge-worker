from pathlib import Path
from fastapi import FastAPI, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.config import get_settings
from app.db import Base, engine, get_db
from app.models import Document, Feedback
from app.schemas import ChatRequest, ChatResponse, Citation, FeedbackRequest
from app.ingestion import extract_text, content_hash, chunk_text
from app.vector_store import add_chunks, search_chunks, delete_document_chunks
from app.llm import generate_answer

Base.metadata.create_all(bind=engine)
app = FastAPI(title=get_settings().app_name, version="1.0.0", description="Grounded enterprise RAG knowledge assistant")
STATIC_DIR = Path(__file__).parent / "static"


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", "app": get_settings().app_name}


@app.get("/api/documents")
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).order_by(Document.created_at.desc()).all()
    return [{"id": d.id, "filename": d.filename, "content_type": d.content_type,
             "char_count": d.char_count, "chunk_count": d.chunk_count,
             "created_at": d.created_at.isoformat()} for d in docs]


@app.post("/api/documents", status_code=201)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    raw = await file.read()
    if not raw:
        raise HTTPException(400, "Uploaded file is empty.")
    digest = content_hash(raw)
    existing = db.query(Document).filter(Document.content_hash == digest).first()
    if existing:
        raise HTTPException(409, f"This file is already indexed as document {existing.id}.")
    try:
        text = extract_text(file.filename or "upload.txt", raw)
        chunks = chunk_text(text)
        if not chunks:
            raise ValueError("No extractable text found in the document.")
        doc = Document(filename=file.filename or "upload", content_hash=digest,
                       content_type=file.content_type or "application/octet-stream",
                       char_count=len(text), chunk_count=len(chunks))
        db.add(doc)
        db.commit()
        db.refresh(doc)
        try:
            add_chunks(doc.id, doc.filename, chunks)
        except Exception:
            db.delete(doc)
            db.commit()
            raise
        return {"id": doc.id, "filename": doc.filename, "char_count": doc.char_count, "chunk_count": doc.chunk_count}
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(500, f"Document indexing failed: {exc}") from exc


@app.delete("/api/documents/{document_id}")
def remove_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(404, "Document not found.")
    delete_document_chunks(doc.id)
    db.delete(doc)
    db.commit()
    return {"deleted": document_id}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    settings = get_settings()
    try:
        retrieved = search_chunks(request.question, request.top_k or settings.top_k)
        answer, provider, model = generate_answer(request.question, retrieved)
        citations = [Citation(document=r["metadata"]["filename"], chunk_id=r["id"],
                              excerpt=r["text"][:500], distance=float(r["distance"])) for r in retrieved]
        return ChatResponse(answer=answer, citations=citations, provider=provider, model=model)
    except Exception as exc:
        raise HTTPException(503, f"Could not generate an answer: {exc}") from exc


@app.post("/api/feedback", status_code=201)
def feedback(request: FeedbackRequest, db: Session = Depends(get_db)):
    item = Feedback(question=request.question, answer=request.answer,
                    rating=request.rating, comment=request.comment)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"id": item.id, "saved": True}


@app.get("/api/metrics")
def metrics(db: Session = Depends(get_db)):
    return {"documents": db.query(Document).count(), "feedback_entries": db.query(Feedback).count(),
            "average_rating": round((sum(x.rating for x in db.query(Feedback).all()) /
                                      max(db.query(Feedback).count(), 1)), 2)}
