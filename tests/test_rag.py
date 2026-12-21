import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.corpus_store import load_corpus  # noqa: E402
from app.main import app  # noqa: E402
from app.rag.chunker import chunk_records, chunk_text  # noqa: E402
from app.rag.citations import abstention_message, validate_citations  # noqa: E402
from app.rag.vector_store import (  # noqa: E402
    create_qdrant_client,
    search_vectors,
    upsert_chunks,
)

client = TestClient(app)


def test_chunk_text_overlap_and_bounds():
    words = [f"tok{i}" for i in range(1200)]
    pieces = chunk_text(" ".join(words), chunk_tokens=500, overlap_tokens=100)
    assert len(pieces) == 3
    first = pieces[0].split()
    second = pieces[1].split()
    assert len(first) == 500
    assert first[-100:] == second[:100]


def test_chunk_records_preserves_provenance():
    records = load_corpus()
    assert len(records) > 0
    chunks = chunk_records(records, chunk_tokens=500, overlap_tokens=100)
    assert len(chunks) >= len(records)
    sample = chunks[0]
    assert sample.source_url.startswith("http")
    assert sample.campus in {"SIMATS Engineering", "SIMATS Deemed University"}
    assert len(sample.chunk_id) == 32


def test_validate_citations_accepts_real_and_flags_hallucinated():
    sources = [
        {
            "doc_id": "d1",
            "title": "Admissions",
            "source_url": "https://simatsengineering.com/admissions",
            "campus": "SIMATS Engineering",
            "category": "admissions",
            "page_number": None,
            "retrieval_date": "2026-12-21",
            "text": "SIMSAT 2027 admissions info.",
            "score": 0.91,
        }
    ]
    valid, invalid = validate_citations("Apply via SIMSAT 2027 [1]. Fake claim [9].", sources)
    assert len(valid) == 1
    assert valid[0]["index"] == 1
    assert invalid == [9]


def test_abstention_multilingual():
    for lang in ("Auto", "English", "தமிழ்", "తెలుగు", "हिन्दी"):
        assert len(abstention_message(lang)) > 20


def test_local_qdrant_embedded_upsert_and_metadata_filter(tmp_path: Path):
    records = load_corpus()[:2]
    chunks = chunk_records(records, chunk_tokens=500, overlap_tokens=100)[:2]
    qclient, mode = create_qdrant_client(local_path=str(tmp_path / "qdb"))
    assert mode == "local"
    vectors = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]]
    assert upsert_chunks(qclient, "test_col", chunks, vectors) == 2

    hits = search_vectors(
        qclient,
        "test_col",
        query_vector=[1.0, 0.0, 0.0, 0.0],
        limit=2,
        category=chunks[0].category,
    )
    assert len(hits) == 1
    assert hits[0]["doc_id"] == chunks[0].doc_id


def test_rag_status_and_missing_key_graceful_response():
    r = client.get("/api/v1/rag/status")
    assert r.status_code == 200
    assert r.json()["vector_mode"] in {"local", "cloud"}

    ask = client.post("/api/v1/chat/ask", json={"question": "What are admissions contacts?"})
    assert ask.status_code == 200
    data = ask.json()
    assert "abstained" in data
    assert "answer" in data
