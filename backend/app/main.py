import logging
import time
import uuid
from typing import Literal
from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.agent.campus_directory import VERIFIED_DIRECTORY
from app.agent.router import route_query
from app.config import get_settings
from app.corpus_store import get_corpus_summary, load_corpus, search_corpus
from app.logging_setup import configure_logging
from app.models import CorpusSearchResponse, HealthResponse
from app.multimodal.language import detect_language
from app.multimodal.validators import validate_upload
from app.rag.service import answer_question
from app.rag.vector_store import create_qdrant_client
from app.state_store import (
    create_ticket,
    get_analytics,
    list_tickets,
    record_feedback,
    record_unanswered,
)

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger("saveetha_buddy.api")

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Independent prototype gateway for Saveetha Buddy — "
        "multilingual, multimodal campus support platform."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def structured_request_logging(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "http_request",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )
    return response


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health_check() -> HealthResponse:
    corpus_count = len(load_corpus())
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        prototype=True,
        corpus_documents=corpus_count,
        providers_configured={
            "gemini": bool(settings.gemini_api_key),
            "qdrant": bool(settings.qdrant_url and settings.qdrant_api_key),
            "supabase": bool(settings.supabase_url and settings.supabase_anon_key),
        },
    )


@app.get("/api/v1/sources/search", response_model=CorpusSearchResponse, tags=["knowledge"])
def search_knowledge_sources(
    q: str = Query(default="", description="Search terms over collected public campus docs"),
    category: str | None = Query(default=None),
    campus: str | None = Query(default=None),
    limit: int = Query(default=8, ge=1, le=25),
) -> CorpusSearchResponse:
    matches = search_corpus(query=q, category=category, campus=campus, limit=limit)
    return CorpusSearchResponse(query=q, total_matches=len(matches), results=matches)


@app.get("/api/v1/sources/summary", tags=["knowledge"])
def corpus_summary() -> dict[str, object]:
    return get_corpus_summary()


class AskRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1500)
    language: str = "Auto"
    campus: str | None = None
    category: str | None = None
    top_k: int = Field(default=5, ge=1, le=10)


@app.get("/api/v1/rag/status", tags=["rag"])
def rag_status() -> dict[str, object]:
    mode = "cloud" if settings.qdrant_url else "local"
    indexed_points = 0
    collection_exists = False
    try:
        qclient, mode = create_qdrant_client(
            local_path=settings.qdrant_local_path,
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key,
        )
        collection_exists = qclient.collection_exists(settings.qdrant_collection)
        if collection_exists:
            indexed_points = qclient.count(settings.qdrant_collection).count
    except Exception as exc:
        logger.warning(f"qdrant_status_check_failed: {exc}")
    return {
        "prototype": True,
        "vector_mode": mode,
        "collection": settings.qdrant_collection,
        "collection_exists": collection_exists,
        "indexed_chunks": indexed_points,
        "gemini_configured": bool(settings.gemini_api_key),
    }


@app.post("/api/v1/chat/ask", tags=["rag"])
def chat_ask(payload: AskRequest) -> dict[str, object]:
    result = answer_question(
        settings=settings,
        question=payload.question,
        language=payload.language,
        campus=payload.campus,
        category=payload.category,
        top_k=payload.top_k,
    )
    if result.get("status") == "insufficient_evidence":
        record_unanswered(payload.question, payload.language, payload.campus)
    return result


class RouteRequest(BaseModel):
    query: str = Field(..., max_length=1500)
    campus: str | None = None


@app.post("/api/v1/agent/route", tags=["agent"])
def agent_route(payload: RouteRequest) -> dict[str, object]:
    return route_query(payload.query, selected_campus=payload.campus).to_dict()


@app.get("/api/v1/campus/directory", tags=["agent"])
def campus_directory() -> dict[str, object]:
    return {
        "prototype": True,
        "attribution": "OpenStreetMap contributors (no invented coordinates)",
        "locations": VERIFIED_DIRECTORY,
    }


@app.post("/api/v1/multimodal/normalize", tags=["multimodal"])
async def normalize_multimodal(
    text: str = Form(default=""),
    language: str = Form(default="Auto"),
    media: UploadFile | None = File(default=None),
) -> dict[str, object]:
    detected = (
        detect_language(text)
        if language == "Auto"
        else {"code": language, "label": language, "mixed": False}
    )
    media_info: dict[str, object] | None = None
    if media is not None:
        raw = await media.read()
        try:
            check = validate_upload(raw, media.content_type or "")
            if not check.ok:
                raise HTTPException(status_code=400, detail=check.error)
            media_info = {
                "filename": media.filename,
                "kind": check.kind,
                "size_bytes": check.size_bytes,
                "discarded_after_validation": True,
            }
        finally:
            del raw
            await media.close()
    return {
        "ok": True,
        "normalized_text": text.strip(),
        "language": detected,
        "media": media_info,
        "gemini_normalization_active": bool(settings.gemini_api_key),
    }


class TicketCreateRequest(BaseModel):
    summary: str = Field(..., min_length=5, max_length=400)
    category: str = Field(..., min_length=2, max_length=80)
    department: str = Field(default="Demo Department", max_length=80)
    campus: str = Field(default="SIMATS Engineering", max_length=120)
    user_note: str | None = Field(default=None, max_length=500)
    confirmed: bool = False


@app.get("/api/v1/tickets", tags=["support"])
def get_tickets() -> dict[str, object]:
    return {"prototype": True, "tickets": list_tickets()}


@app.post("/api/v1/tickets", tags=["support"])
def post_ticket(payload: TicketCreateRequest) -> dict[str, object]:
    if not payload.confirmed:
        raise HTTPException(
            status_code=400,
            detail="Explicit confirmation is required before creating a support ticket.",
        )
    return create_ticket(
        summary=payload.summary,
        category=payload.category,
        department=payload.department,
        campus=payload.campus,
        user_note=payload.user_note,
    )


class FeedbackRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    rating: Literal["up", "down"]
    language: str = "Auto"
    comment: str | None = Field(default=None, max_length=500)


@app.post("/api/v1/feedback", tags=["support"])
def post_feedback(payload: FeedbackRequest) -> dict[str, object]:
    return record_feedback(
        query=payload.query,
        rating=payload.rating,
        language=payload.language,
        comment=payload.comment,
    )


@app.get("/api/v1/admin/analytics", tags=["admin"])
def admin_analytics() -> dict[str, object]:
    records = load_corpus()
    summary = get_corpus_summary()
    state = get_analytics()
    return {
        "prototype": True,
        "corpus": summary,
        "documents": [
            {
                "doc_id": r.doc_id,
                "title": r.title,
                "campus": r.campus,
                "category": r.category,
                "source_url": str(r.source_url),
                "page_number": r.page_number,
                "retrieval_date": r.retrieval_date,
                "hash_short": r.content_hash[:12],
                "content_type": r.content_type,
            }
            for r in records
        ],
        "activity": state,
    }
