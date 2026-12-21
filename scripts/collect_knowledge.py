"""Phase 02 — Modular public university knowledge collector for Saveetha Buddy.

Collects ONLY publicly accessible, approved official university pages and PDFs.
Stores full provenance (source_url, title, page_number, campus, category,
retrieval_date, content_hash), cleans boilerplate, deduplicates by SHA-256 hash,
and refuses private student record patterns.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.robotparser
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import pymupdf
import httpx
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "scripts" / "sources_manifest.json"
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_PATH = ROOT / "data" / "processed" / "knowledge_corpus.jsonl"

USER_AGENT = "SaveethaBuddyPrototypeBot/0.1 (independent academic prototype; public pages only)"
PII_PATTERNS = [
    re.compile(r"\breg(?:ister)?\s*(?:no|number)\s*[:\-]?\s*\d{6,}", re.I),
    re.compile(r"\bpassword\s*[:\-]", re.I),
    re.compile(r"\bstudent\s+portal\s+login\b", re.I),
]


def normalize_text(text: str) -> str:
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def contains_private_record_hint(text: str) -> bool:
    return any(pat.search(text) for pat in PII_PATTERNS)


def is_allowed_by_robots(url: str, cache: dict[str, urllib.robotparser.RobotFileParser]) -> bool:
    parsed = urlparse(url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    if origin not in cache:
        rp = urllib.robotparser.RobotFileParser()
        rp.set_url(f"{origin}/robots.txt")
        try:
            resp = httpx.get(f"{origin}/robots.txt", timeout=10, follow_redirects=True)
            if resp.status_code == 200:
                rp.parse(resp.text.splitlines())
            else:
                return True
        except httpx.HTTPError:
            return True
        cache[origin] = rp
    return cache[origin].can_fetch(USER_AGENT, url)


def extract_html(html: str) -> tuple[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else "Untitled Page"
    for tag in soup(["script", "style", "noscript", "svg", "iframe", "form"]):
        tag.decompose()
    main = soup.find("main") or soup.find("article") or soup.body or soup
    chunks: list[str] = []
    for elem in main.find_all(["h1", "h2", "h3", "h4", "p", "li", "td", "th"]):
        line = elem.get_text(" ", strip=True)
        if line and len(line) >= 3:
            chunks.append(line)
    text = normalize_text("\n".join(chunks))
    return title, text


def extract_pdf_pages(pdf_path: Path) -> list[tuple[int, str]]:
    pages: list[tuple[int, str]] = []
    with pymupdf.open(pdf_path) as doc:
        for idx, page in enumerate(doc, start=1):
            cleaned = normalize_text(page.get_text("text"))
            if cleaned:
                pages.append((idx, cleaned))
    return pages


def collect(manifest_path: Path, output_path: Path, timeout: float = 20.0) -> dict[str, Any]:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    sources = manifest.get("sources", [])
    retrieval_date = datetime.now(timezone.utc).date().isoformat()

    robots_cache: dict[str, urllib.robotparser.RobotFileParser] = {}
    seen_hashes: set[str] = set()
    records: list[dict[str, Any]] = []
    report: dict[str, Any] = {
        "retrieval_date": retrieval_date,
        "attempted": len(sources),
        "collected": 0,
        "duplicates_skipped": 0,
        "failed": [],
        "robots_skipped": [],
    }

    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/pdf,*/*;q=0.8"}
    with httpx.Client(headers=headers, timeout=timeout, follow_redirects=True) as client:
        for src in sources:
            url = src["url"]
            campus = src["campus"]
            category = src["category"]
            expected_type = src.get("type", "html")

            if not is_allowed_by_robots(url, robots_cache):
                report["robots_skipped"].append(url)
                continue

            try:
                resp = client.get(url)
                resp.raise_for_status()
            except httpx.HTTPError as exc:
                report["failed"].append({"url": url, "error": str(exc)})
                continue

            ctype = resp.headers.get("content-type", "").lower()
            is_pdf = expected_type == "pdf" or "application/pdf" in ctype or url.lower().endswith(".pdf")

            if is_pdf:
                pdf_slug = hashlib.sha256(url.encode()).hexdigest()[:12]
                pdf_file = RAW_DIR / f"{pdf_slug}.pdf"
                pdf_file.write_bytes(resp.content)
                for page_num, text in extract_pdf_pages(pdf_file):
                    if contains_private_record_hint(text):
                        continue
                    digest = sha256_text(text)
                    if digest in seen_hashes:
                        report["duplicates_skipped"] += 1
                        continue
                    seen_hashes.add(digest)
                    records.append(
                        {
                            "doc_id": f"{pdf_slug}-p{page_num}",
                            "source_url": str(resp.url),
                            "title": src.get("title") or pdf_file.name,
                            "campus": campus,
                            "category": category,
                            "page_number": page_num,
                            "retrieval_date": retrieval_date,
                            "content_hash": digest,
                            "content_type": "application/pdf",
                            "text": text,
                        }
                    )
                report["collected"] += 1
            else:
                html_title, text = extract_html(resp.text)
                if len(text) < 40 or contains_private_record_hint(text):
                    report["failed"].append(
                        {"url": url, "error": "Insufficient public text or filtered content"}
                    )
                    continue
                digest = sha256_text(text)
                if digest in seen_hashes:
                    report["duplicates_skipped"] += 1
                    continue
                seen_hashes.add(digest)
                doc_slug = hashlib.sha256(url.encode()).hexdigest()[:12]
                records.append(
                    {
                        "doc_id": doc_slug,
                        "source_url": str(resp.url),
                        "title": src.get("title") or html_title,
                        "campus": campus,
                        "category": category,
                        "page_number": None,
                        "retrieval_date": retrieval_date,
                        "content_hash": digest,
                        "content_type": "text/html",
                        "text": text[:20000],
                    }
                )
                report["collected"] += 1

    with output_path.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    report["total_records"] = len(records)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect approved public Saveetha sources.")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output", type=Path, default=PROCESSED_PATH)
    args = parser.parse_args()
    summary = collect(args.manifest, args.output)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
