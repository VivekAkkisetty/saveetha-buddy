"""Phase 03 — Chunk & index collected public documents into free local Qdrant (or Cloud).

Run after adding free GEMINI_API_KEY in .env:
    .venv/bin/python scripts/index_qdrant.py
    .venv/bin/python scripts/index_qdrant.py --verify-only
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.config import get_settings  # noqa: E402
from app.corpus_store import load_corpus  # noqa: E402
from app.rag.chunker import chunk_records  # noqa: E402
from app.rag.service import (  # noqa: E402
    DEFAULT_EMBEDDING_CANDIDATES,
    embed_texts,
    verify_available_models,
)
from app.rag.vector_store import create_qdrant_client, upsert_chunks  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Index Saveetha Buddy corpus into Qdrant.")
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--chunk-tokens", type=int, default=500)
    parser.add_argument("--overlap-tokens", type=int, default=100)
    args = parser.parse_args()

    settings = get_settings()
    if not settings.gemini_api_key:
        print(
            "GEMINI_API_KEY is empty in .env. Add a free key from "
            "https://aistudio.google.com/app/apikey and re-run."
        )
        return 1

    model_info = verify_available_models(settings.gemini_api_key)
    print("Verified available Gemini models:", json.dumps(model_info, indent=2))
    if args.verify_only:
        return 0

    records = load_corpus()
    if not records:
        print("No corpus records found. Run scripts/collect_knowledge.py first.")
        return 1

    chunks = chunk_records(
        records, chunk_tokens=args.chunk_tokens, overlap_tokens=args.overlap_tokens
    )
    embed_model = (
        (settings.gemini_embedding_model or "").strip()
        or (model_info["embedding_candidates"][0] if model_info["embedding_candidates"] else DEFAULT_EMBEDDING_CANDIDATES[0])
    )
    print(f"Prepared {len(chunks)} chunks from {len(records)} records using '{embed_model}'.")

    qclient, mode = create_qdrant_client(
        local_path=settings.qdrant_local_path,
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key,
    )

    total_upserted = 0
    vector_dim: int | None = None
    for start in range(0, len(chunks), args.batch_size):
        batch = chunks[start : start + args.batch_size]
        vectors = embed_texts(
            settings.gemini_api_key,
            [c.text for c in batch],
            model=embed_model,
        )
        if vectors and vector_dim is None:
            vector_dim = len(vectors[0])
        total_upserted += upsert_chunks(qclient, settings.qdrant_collection, batch, vectors)

    print(
        json.dumps(
            {
                "mode": mode,
                "collection": settings.qdrant_collection,
                "embedding_model": embed_model,
                "vector_dim": vector_dim,
                "chunks_indexed": total_upserted,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
