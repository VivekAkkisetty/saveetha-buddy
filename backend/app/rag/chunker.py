"""Phase 03 — Provenance-preserving chunker (default: 500 tokens, 100 overlap).

Uses a whitespace/punctuation token approximation (~1 token ≈ 1 word/symbol chunk)
so it runs natively with zero model downloads on Apple Silicon.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Iterable

from app.models import KnowledgeSourceRecord


@dataclass(frozen=True)
class DocumentChunk:
    chunk_id: str
    doc_id: str
    chunk_index: int
    text: str
    source_url: str
    title: str
    campus: str
    category: str
    page_number: int | None
    retrieval_date: str
    content_hash: str
    token_count: int

    def to_payload(self) -> dict[str, object]:
        return {
            "chunk_id": self.chunk_id,
            "doc_id": self.doc_id,
            "chunk_index": self.chunk_index,
            "text": self.text,
            "source_url": self.source_url,
            "title": self.title,
            "campus": self.campus,
            "category": self.category,
            "page_number": self.page_number,
            "retrieval_date": self.retrieval_date,
            "content_hash": self.content_hash,
            "token_count": self.token_count,
        }


def chunk_text(text: str, chunk_tokens: int = 500, overlap_tokens: int = 100) -> list[str]:
    if chunk_tokens <= 0:
        raise ValueError("chunk_tokens must be positive")
    if overlap_tokens < 0 or overlap_tokens >= chunk_tokens:
        raise ValueError("overlap_tokens must be >= 0 and < chunk_tokens")

    tokens = text.split()
    if not tokens:
        return []
    if len(tokens) <= chunk_tokens:
        return [" ".join(tokens)]

    step = chunk_tokens - overlap_tokens
    chunks: list[str] = []
    start = 0
    while start < len(tokens):
        end = start + chunk_tokens
        chunks.append(" ".join(tokens[start:end]))
        if end >= len(tokens):
            break
        start += step
    return chunks


def chunk_records(
    records: Iterable[KnowledgeSourceRecord],
    chunk_tokens: int = 500,
    overlap_tokens: int = 100,
) -> list[DocumentChunk]:
    out: list[DocumentChunk] = []
    for rec in records:
        pieces = chunk_text(rec.text, chunk_tokens=chunk_tokens, overlap_tokens=overlap_tokens)
        for idx, piece in enumerate(pieces):
            chunk_digest = hashlib.sha256(f"{rec.doc_id}:{idx}:{piece}".encode("utf-8")).hexdigest()
            out.append(
                DocumentChunk(
                    chunk_id=chunk_digest[:32],
                    doc_id=rec.doc_id,
                    chunk_index=idx,
                    text=piece,
                    source_url=str(rec.source_url),
                    title=rec.title,
                    campus=rec.campus,
                    category=rec.category,
                    page_number=rec.page_number,
                    retrieval_date=rec.retrieval_date,
                    content_hash=rec.content_hash,
                    token_count=len(piece.split()),
                )
            )
    return out
