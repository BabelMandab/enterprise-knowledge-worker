import pytest
from app.ingestion import chunk_text, content_hash, extract_text


def test_chunk_text_respects_overlap():
    words = [f"w{i}" for i in range(20)]
    chunks = chunk_text(" ".join(words), size=8, overlap=2)
    assert len(chunks) == 3
    assert chunks[0].split()[-2:] == chunks[1].split()[:2]


def test_chunk_text_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_text("hello world", size=5, overlap=5)


def test_content_hash_is_deterministic():
    assert content_hash(b"abc") == content_hash(b"abc")
    assert content_hash(b"abc") != content_hash(b"abd")


def test_extract_text_from_txt():
    assert extract_text("notes.txt", b"hello knowledge worker") == "hello knowledge worker"


def test_unsupported_file_type():
    with pytest.raises(ValueError):
        extract_text("image.png", b"not really an image")
