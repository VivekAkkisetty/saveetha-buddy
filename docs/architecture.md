# Architecture — Saveetha Buddy

Target end-to-end architecture from `Saveetha_Buddy_Pro_Implementation_Blueprint.pdf`:

```text
Next.js client (frontend/)
  → FastAPI gateway (backend/)
    → Gemini multimodal input normalization (Phase 04)
      → LangGraph router: knowledge / admissions / academics / navigation / support (Phase 06)
        → LangChain retrieval from Qdrant Cloud (Phase 03)
          → Gemini grounded answer + validated citations + optional audio (Phases 03–04)
            → Supabase Auth, PostgreSQL + RLS, optional Storage (Phases 07–08)
```

## Current Phase Scope
- **Phase 01 (Implemented):** Repo layout, `.env.example`, `.gitignore`, FastAPI `/health`, CORS allowlist, structured JSON request logging, `X-Request-ID`, Next.js shell with real enhanced daylight/dusk SIMATS Engineering backdrops.
- **Phase 02 (Implemented):** Modular public collector (`scripts/collect_knowledge.py`) respecting `robots.txt`, using `BeautifulSoup` + `PyMuPDF`, SHA-256 content deduplication, private-record hint filtering, and searchable JSONL corpus endpoint (`/api/v1/sources/search`).
