from pydantic import BaseModel, HttpUrl


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    environment: str
    prototype: bool = True
    corpus_documents: int = 0
    providers_configured: dict[str, bool]


class KnowledgeSourceRecord(BaseModel):
    doc_id: str
    source_url: HttpUrl
    title: str
    campus: str
    category: str
    page_number: int | None = None
    retrieval_date: str
    content_hash: str
    content_type: str
    text: str


class CorpusSearchResponse(BaseModel):
    query: str
    total_matches: int
    results: list[KnowledgeSourceRecord]
