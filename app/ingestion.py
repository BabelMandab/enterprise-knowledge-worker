import csv
import hashlib
import io
from pathlib import Path
from pypdf import PdfReader
from docx import Document as DocxDocument
from app.config import get_settings


def extract_text(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == ".docx":
        doc = DocxDocument(io.BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    if suffix == ".csv":
        rows = csv.reader(io.StringIO(content.decode("utf-8", errors="replace")))
        return "\n".join(" | ".join(row) for row in rows)
    if suffix in {".txt", ".md", ".markdown"}:
        return content.decode("utf-8", errors="replace")
    raise ValueError("Unsupported file type. Upload PDF, DOCX, CSV, TXT or MD.")


def content_hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def chunk_text(text: str, size: int | None = None, overlap: int | None = None) -> list[str]:
    settings = get_settings()
    size = size or settings.chunk_size
    overlap = settings.chunk_overlap if overlap is None else overlap
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Require size > overlap >= 0.")
    words = text.split()
    chunks, start = [], 0
    while start < len(words):
        part = words[start:start + size]
        if not part:
            break
        chunks.append(" ".join(part))
        if start + size >= len(words):
            break
        start += size - overlap
    return chunks
