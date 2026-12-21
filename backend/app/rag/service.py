"""Phase 03 — Grounded RAG answer service using official google-genai SDK (>=3.8.0)."""

from __future__ import annotations

from typing import Any

from app.config import Settings
from app.rag.citations import abstention_message, validate_citations
from app.rag.vector_store import create_qdrant_client, search_vectors

DEFAULT_CHAT_CANDIDATES = ("gemini-3.5-flash-lite", "gemini-4-hydrogen", "gemini-3.1-flash-lite")
DEFAULT_EMBEDDING_CANDIDATES = ("gemini-embedding-001", "gemini-embedding-2")
MIN_EVIDENCE_SCORE = 0.35

SYSTEM_INSTRUCTION = (
    "You are Saveetha Buddy, an independent prototype campus support assistant for "
    "Saveetha / SIMATS Engineering. Answer ONLY using the numbered official excerpts provided "
    "in the prompt. Do NOT invent bus timings, hostel fees, phone numbers, dates, or policies. "
    "Cite supporting excerpts inline using [1], [2], etc. matching ONLY the provided excerpt numbers. "
    "Keep campus identities separate (SIMATS Engineering vs SIMATS Deemed University vs SEC). "
    "If the excerpts do not contain enough evidence to answer accurately, state clearly that "
    "verified official evidence is not available in the current public corpus."
)


def _create_genai_client(api_key: str):
    from google import genai

    return genai.Client(api_key=api_key)


def embed_texts(
    api_key: str, texts: list[str], model: str = "gemini-embedding-001"
) -> list[list[float]]:
    client = _create_genai_client(api_key)
    response = client.models.embed_content(model=model, contents=texts)
    embeddings = getattr(response, "embeddings", None) or []
    return [list(item.values) for item in embeddings]


def verify_available_models(api_key: str) -> dict[str, list[str]]:
    client = _create_genai_client(api_key)
    names: list[str] = []
    for m in client.models.list():
        name = getattr(m, "name", "")
        if name:
            names.append(name.removeprefix("models/"))
    chat_available = [c for c in DEFAULT_CHAT_CANDIDATES if c in names]
    embed_available = [e for e in DEFAULT_EMBEDDING_CANDIDATES if e in names]
    return {
        "chat_candidates": chat_available,
        "embedding_candidates": embed_available,
        "total_listed": len(names),
    }


def _resolve_chat_model(settings: Settings) -> str:
    return (settings.gemini_chat_model or "").strip() or DEFAULT_CHAT_CANDIDATES[0]


def _resolve_embedding_model(settings: Settings) -> str:
    return (settings.gemini_embedding_model or "").strip() or DEFAULT_EMBEDDING_CANDIDATES[0]


def _build_grounded_prompt(
    question: str, sources: list[dict[str, Any]], language: str
) -> str:
    evidence_blocks: list[str] = []
    for idx, src in enumerate(sources, start=1):
        page_info = f" (Page {src['page_number']})" if src.get("page_number") else ""
        evidence_blocks.append(
            f"[{idx}] {src.get('title', 'Official Source')}{page_info} | "
            f"Campus: {src.get('campus', 'Unknown')} | "
            f"Category: {src.get('category', 'general')} | "
            f"URL: {src.get('source_url', '')}\n"
            f"Excerpt: {src.get('text', '')}"
        )
    lang_directive = (
        "Respond in the same language as the user's question (English, Tamil, Telugu, or Hindi)."
        if language == "Auto"
        else f"Respond in {language}."
    )
    joined_evidence = "\n\n".join(evidence_blocks)
    return (
        f"{SYSTEM_INSTRUCTION}\n\n"
        f"{lang_directive}\n\n"
        f"OFFICIAL EXCERPTS:\n{joined_evidence}\n\n"
        f"USER QUESTION:\n{question}\n\n"
        "ANSWER:"
    )


def answer_question(
    settings: Settings,
    question: str,
    language: str = "Auto",
    campus: str | None = None,
    category: str | None = None,
    top_k: int = 5,
) -> dict[str, Any]:
    if not settings.gemini_api_key:
        return {
            "status": "gemini_key_missing",
            "abstained": True,
            "answer": (
                "Grounded AI answers need a free GEMINI_API_KEY in your local .env file "
                "(from https://aistudio.google.com/app/apikey). Meanwhile, live public source "
                "keyword search is available right now with zero API key."
            ),
            "citations": [],
            "invalid_citations": [],
            "model": None,
            "vector_mode": "cloud" if settings.qdrant_url else "local",
        }

    qclient, mode = create_qdrant_client(
        local_path=settings.qdrant_local_path,
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key,
    )
    if not qclient.collection_exists(settings.qdrant_collection):
        return {
            "status": "index_missing",
            "abstained": True,
            "answer": (
                "The local vector index has not been built yet. Run "
                "`.venv/bin/python scripts/index_qdrant.py` after setting GEMINI_API_KEY."
            ),
            "citations": [],
            "invalid_citations": [],
            "model": None,
            "vector_mode": mode,
        }

    embed_model = _resolve_embedding_model(settings)
    query_vec = embed_texts(settings.gemini_api_key, [question], model=embed_model)[0]
    retrieved = search_vectors(
        client=qclient,
        collection_name=settings.qdrant_collection,
        query_vector=query_vec,
        limit=top_k,
        campus=campus,
        category=category,
    )

    if not retrieved or max(s.get("score", 0.0) for s in retrieved) < MIN_EVIDENCE_SCORE:
        return {
            "status": "insufficient_evidence",
            "abstained": True,
            "answer": abstention_message(language),
            "citations": [],
            "invalid_citations": [],
            "model": _resolve_chat_model(settings),
            "vector_mode": mode,
        }

    chat_model = _resolve_chat_model(settings)
    prompt = _build_grounded_prompt(question=question, sources=retrieved, language=language)
    client = _create_genai_client(settings.gemini_api_key)
    interaction = client.interactions.create(model=chat_model, input=prompt, store=False)
    raw_answer = (interaction.output_text or "").strip()

    if not raw_answer:
        return {
            "status": "empty_response",
            "abstained": True,
            "answer": abstention_message(language),
            "citations": [],
            "invalid_citations": [],
            "model": chat_model,
            "vector_mode": mode,
        }

    valid_citations, invalid_citations = validate_citations(raw_answer, retrieved)
    return {
        "status": "ok",
        "abstained": len(valid_citations) == 0,
        "answer": raw_answer,
        "citations": valid_citations,
        "invalid_citations": invalid_citations,
        "model": chat_model,
        "vector_mode": mode,
    }
