# Saveetha Buddy

> **Your Campus. Your Language. Your Buddy.**  
> *Independent prototype — not an official Saveetha University / SIMATS / SEC service until approved.*

A multilingual, multimodal campus support platform built for native Apple Silicon (MacBook Air M5) development using cloud AI inference, cloud vector storage, and managed PostgreSQL.

## Repository Structure

```text
saveetha-buddy/
├── backend/       # FastAPI gateway (health, CORS, structured logs, corpus search)
├── frontend/      # Next.js 15 + TypeScript + Tailwind CSS UI (Saveetha Buddy v2)
├── scripts/       # Phase 02 modular public knowledge collectors & source manifest
├── data/          # Raw snapshots (gitignored) & processed traceable JSONL corpus
├── tests/         # Pytest suite (health, provenance, deduplication, PII filter)
├── docs/          # Architecture, phase log, and knowledge source audit
└── design-assets/ # Enhanced daylight/dusk campus backdrops, DESIGN.md, UI previews
```

## Quick Start (Apple Silicon ARM64)

### 1. Environment Variables
```bash
cp .env.example .env
```
Never commit `.env` or put API keys in `NEXT_PUBLIC_*` variables.

### 2. Backend (Python 3.12 + FastAPI)
```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```
Health check: http://127.0.0.1:8000/health  
API docs: http://127.0.0.1:8000/docs

### 3. Frontend (Next.js + Node.js LTS)
```bash
cd frontend
npm install
npm run dev
```
Open: http://localhost:3000

### 4. Collect Public Campus Knowledge (Phase 02)
```bash
.venv/bin/python scripts/collect_knowledge.py
```

### 5. Run Tests
```bash
.venv/bin/pytest -v
```

## Campus / Institution Separation
This prototype explicitly tags each ingested public document by institution:
- **SIMATS Engineering** (`saveetha.com` / `simatsengineering.com` — Deemed University)
- **Saveetha Engineering College (SEC)** (`saveetha.ac.in` — Autonomous, Anna University affiliated)

This prevents mixing policies, contacts, or admission rules across institutions.
