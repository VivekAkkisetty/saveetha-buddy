import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from collect_knowledge import contains_private_record_hint, extract_html, sha256_text  # noqa: E402


def test_extract_html_cleans_scripts_and_keeps_content():
    html = """
    <html><head><title>Saveetha Test Page</title><script>alert(1)</script></head>
    <body><main><h1>Admissions</h1><p>Public eligibility guidelines.</p></main></body></html>
    """
    title, text = extract_html(html)
    assert title == "Saveetha Test Page"
    assert "Admissions" in text
    assert "alert(1)" not in text


def test_private_record_filter_blocks_hints():
    assert contains_private_record_hint("Register Number: 192211045") is True
    assert contains_private_record_hint("Public bus timings from Tambaram") is False


def test_sha256_deterministic():
    assert sha256_text("hello") == sha256_text("hello")
    assert sha256_text("hello") != sha256_text("world")


def test_corpus_jsonl_if_present_has_full_provenance():
    corpus = ROOT / "data" / "processed" / "knowledge_corpus.jsonl"
    if not corpus.exists():
        return
    required = {
        "doc_id",
        "source_url",
        "title",
        "campus",
        "category",
        "retrieval_date",
        "content_hash",
        "text",
    }
    hashes = set()
    lines = [ln for ln in corpus.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(lines) > 0
    for ln in lines:
        rec = json.loads(ln)
        assert required.issubset(rec.keys())
        assert rec["source_url"].startswith("http")
        assert rec["content_hash"] not in hashes, "Duplicate hash detected in corpus"
        hashes.add(rec["content_hash"])
