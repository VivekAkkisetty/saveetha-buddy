"""Phase 03 — Free local embedded Qdrant store (zero billing / zero Docker).

Automatically switches to Qdrant Cloud ONLY if QDRANT_URL is explicitly set in .env.
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    VectorParams,
)

from app.rag.chunker import DocumentChunk

ROOT = Path(__file__).resolve().parents[3]


def create_qdrant_client(
    local_path: str = "data/qdrant_local",
    url: str | None = None,
    api_key: str | None = None,
) -> tuple[QdrantClient, str]:
    if url and url.strip():
        return QdrantClient(url=url.strip(), api_key=(api_key or None)), "cloud"
    resolved = Path(local_path)
    if not resolved.is_absolute():
        resolved = ROOT / resolved
    resolved.mkdir(parents=True, exist_ok=True)
    return QdrantClient(path=str(resolved)), "local"


def ensure_collection(
    client: QdrantClient, collection_name: str, vector_size: int
) -> None:
    if client.collection_exists(collection_name):
        info = client.get_collection(collection_name)
        existing = info.config.params.vectors
        existing_size = existing.size if hasattr(existing, "size") else None
        if existing_size is not None and existing_size != vector_size:
            raise ValueError(
                f"Collection '{collection_name}' expects vector dim {existing_size}, "
                f"but embedding model returned {vector_size}."
            )
        return
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )


def deterministic_point_id(chunk_id: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"saveetha-buddy:{chunk_id}"))


def upsert_chunks(
    client: QdrantClient,
    collection_name: str,
    chunks: list[DocumentChunk],
    vectors: list[list[float]],
) -> int:
    if len(chunks) != len(vectors):
        raise ValueError("chunks and vectors length mismatch")
    if not chunks:
        return 0
    ensure_collection(client, collection_name, len(vectors[0]))
    points = [
        PointStruct(
            id=deterministic_point_id(chunk.chunk_id),
            vector=vec,
            payload=chunk.to_payload(),
        )
        for chunk, vec in zip(chunks, vectors)
    ]
    client.upsert(collection_name=collection_name, points=points)
    return len(points)


def search_vectors(
    client: QdrantClient,
    collection_name: str,
    query_vector: list[float],
    limit: int = 5,
    campus: str | None = None,
    category: str | None = None,
) -> list[dict[str, Any]]:
    if not client.collection_exists(collection_name):
        return []
    conditions: list[FieldCondition] = []
    if campus:
        conditions.append(FieldCondition(key="campus", match=MatchValue(value=campus)))
    if category:
        conditions.append(FieldCondition(key="category", match=MatchValue(value=category)))
    query_filter = Filter(must=conditions) if conditions else None

    result = client.query_points(
        collection_name=collection_name,
        query=query_vector,
        query_filter=query_filter,
        limit=limit,
        with_payload=True,
    )
    items: list[dict[str, Any]] = []
    for pt in result.points:
        payload = dict(pt.payload or {})
        payload["score"] = round(float(pt.score), 4)
        items.append(payload)
    return items
