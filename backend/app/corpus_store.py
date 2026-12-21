"""Cached, inverted-index corpus reader for fast concurrent public source lookup.

Time complexity:
- Cold load / file update: O(D * T) where D = docs, T = tokens per doc.
- Cached search: O(sum(df(term))) instead of re-reading JSONL and scanning full text.
Cache invalidates automatically when the corpus file's mtime_ns or size changes.
"""

from __future__ import annotations

import json
import re
import threading
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from app.models import KnowledgeSourceRecord

DEFAULT_CORPUS_PATH = (
    Path(__file__).resolve().parents[2] / "data" / "processed" / "knowledge_corpus.jsonl"
)
_TOKEN_RE = re.compile(r"[a-z0-9\u0B80-\u0BFF\u0C00-\u0C7F\u0900-\u097F]+")


def _tokenize(text: str) -> list[str]:
    return [tok for tok in _TOKEN_RE.findall(text.lower()) if len(tok) > 1]


@dataclass(frozen=True)
class _CorpusIndex:
    signature: tuple[int, int]
    records: tuple[KnowledgeSourceRecord, ...]
    # term -> list of (doc_idx, weighted_tf)
    postings: dict[str, tuple[tuple[int, int], ...]]
    by_category: dict[str, int]
    by_campus: dict[str, int]


_LOCK = threading.RLock()
_CACHE: dict[Path, _CorpusIndex] = {}


def _build_index(corpus_path: Path) -> _CorpusIndex:
    if not corpus_path.exists():
        return _CorpusIndex(
            signature=(0, 0),
            records=(),
            postings={},
            by_category={},
            by_campus={},
        )
    stat = corpus_path.stat()
    signature = (stat.st_mtime_ns, stat.st_size)

    records: list[KnowledgeSourceRecord] = []
    temp_postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
    by_category: Counter[str] = Counter()
    by_campus: Counter[str] = Counter()

    with corpus_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = KnowledgeSourceRecord.model_validate(json.loads(line))
            doc_idx = len(records)
            records.append(rec)
            by_category[rec.category] += 1
            by_campus[rec.campus] += 1

            # Weight title/category/campus higher than body tokens for better precision.
            tf: Counter[str] = Counter(_tokenize(rec.text))
            for tok in _tokenize(f"{rec.title} {rec.category} {rec.campus}"):
                tf[tok] += 3
            for tok, count in tf.items():
                temp_postings[tok].append((doc_idx, count))

    frozen_postings = {tok: tuple(pairs) for tok, pairs in temp_postings.items()}
    return _CorpusIndex(
        signature=signature,
        records=tuple(records),
        postings=frozen_postings,
        by_category=dict(by_category),
        by_campus=dict(by_campus),
    )


def _get_index(corpus_path: Path = DEFAULT_CORPUS_PATH) -> _CorpusIndex:
    resolved = corpus_path.resolve()
    current_sig = (0, 0)
    if resolved.exists():
        st = resolved.stat()
        current_sig = (st.st_mtime_ns, st.st_size)

    cached = _CACHE.get(resolved)
    if cached is not None and cached.signature == current_sig:
        return cached

    with _LOCK:
        cached = _CACHE.get(resolved)
        if cached is not None and cached.signature == current_sig:
            return cached
        rebuilt = _build_index(resolved)
        _CACHE[resolved] = rebuilt
        return rebuilt


def load_corpus(corpus_path: Path = DEFAULT_CORPUS_PATH) -> list[KnowledgeSourceRecord]:
    return list(_get_index(corpus_path).records)


def get_corpus_summary(corpus_path: Path = DEFAULT_CORPUS_PATH) -> dict[str, object]:
    idx = _get_index(corpus_path)
    return {
        "prototype": True,
        "total_records": len(idx.records),
        "by_category": idx.by_category,
        "by_campus": idx.by_campus,
    }


def search_corpus(
    query: str,
    category: str | None = None,
    campus: str | None = None,
    limit: int = 8,
    corpus_path: Path = DEFAULT_CORPUS_PATH,
) -> list[KnowledgeSourceRecord]:
    idx = _get_index(corpus_path)
    if not idx.records:
        return []

    cat_filter = category.lower() if category else None
    campus_filter = campus.lower() if campus else None

    def _matches(rec: KnowledgeSourceRecord) -> bool:
        if cat_filter and rec.category.lower() != cat_filter:
            return False
        if campus_filter and campus_filter not in rec.campus.lower():
            return False
        return True

    terms = set(_tokenize(query))
    if not terms:
        return [r for r in idx.records if _matches(r)][:limit]

    scores: Counter[int] = Counter()
    for term in terms:
        for doc_idx, weight in idx.postings.get(term, ()):
            scores[doc_idx] += weight

    ranked = [
        (score, doc_idx)
        for doc_idx, score in scores.items()
        if _matches(idx.records[doc_idx])
    ]
    ranked.sort(key=lambda item: (-item[0], item[1]))
    return [idx.records[doc_idx] for _, doc_idx in ranked[:limit]]
