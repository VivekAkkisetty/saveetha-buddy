import concurrent.futures
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.corpus_store import search_corpus  # noqa: E402


def test_inverted_index_cache_and_invalidation(tmp_path: Path):
    corpus = tmp_path / "mini.jsonl"
    doc1 = {
        "doc_id": "1",
        "source_url": "https://simatsengineering.com/admissions",
        "title": "Admissions 2027",
        "campus": "SIMATS Engineering",
        "category": "admissions",
        "page_number": None,
        "retrieval_date": "2026-12-21",
        "content_hash": "aaa",
        "content_type": "text/html",
        "text": "Apply via SIMSAT 2027 portal.",
    }
    corpus.write_text(json.dumps(doc1) + "\n", encoding="utf-8")
    assert len(search_corpus("SIMSAT", corpus_path=corpus)) == 1
    assert len(search_corpus("hostel", corpus_path=corpus)) == 0

    # Append new document; mtime/size change should invalidate cache automatically.
    doc2 = {
        **doc1,
        "doc_id": "2",
        "title": "Hostel Info",
        "category": "hostel",
        "content_hash": "bbb",
        "text": "Separate hostel accommodation facilities.",
    }
    corpus.write_text(json.dumps(doc1) + "\n" + json.dumps(doc2) + "\n", encoding="utf-8")
    hits = search_corpus("hostel", corpus_path=corpus)
    assert len(hits) == 1 and hits[0].doc_id == "2"


def test_concurrent_search_speed():
    # Warm cache once, then run 40 concurrent searches across 8 threads.
    assert len(search_corpus("SAIL library", limit=3)) >= 1

    def _run_query(q: str) -> float:
        t0 = time.perf_counter()
        search_corpus(q, limit=5)
        return (time.perf_counter() - t0) * 1000.0

    queries = ["admissions", "SAIL library", "placements", "hostel", "transport"] * 8
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        latencies_ms = list(pool.map(_run_query, queries))

    latencies_ms.sort()
    median_ms = latencies_ms[len(latencies_ms) // 2]
    assert median_ms < 5.0, f"Expected sub-5ms median cached search, got {median_ms:.2f}ms"
