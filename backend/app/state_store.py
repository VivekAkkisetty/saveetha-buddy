"""Phase 07 & 08 — Free local SQLite (WAL mode) persistence for tickets, feedback & audit logs.

Parameterized queries prevent SQL injection; WAL mode supports concurrent readers/writers.
Switch seamlessly to Supabase PostgreSQL + RLS via supabase/migrations/001_initial_schema.sql.
"""

from __future__ import annotations

import secrets
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = ROOT / "data" / "app_state.db"
_LOCK = threading.Lock()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _connect(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=10, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    with _LOCK, _connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS support_tickets (
                ticket_id TEXT PRIMARY KEY,
                summary TEXT NOT NULL,
                category TEXT NOT NULL,
                department TEXT NOT NULL,
                campus TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Open',
                user_note TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS feedback_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                rating TEXT NOT NULL CHECK(rating IN ('up', 'down')),
                language TEXT NOT NULL,
                comment TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS unanswered_queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                language TEXT NOT NULL,
                campus TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                target TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_tickets_status ON support_tickets(status);
            CREATE INDEX IF NOT EXISTS idx_feedback_rating ON feedback_events(rating);
            """
        )


def create_ticket(
    summary: str,
    category: str,
    department: str = "Demo Department",
    campus: str = "SIMATS Engineering",
    user_note: str | None = None,
    db_path: Path = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    init_db(db_path)
    ticket_id = f"SB-{secrets.token_hex(3).upper()}"
    created_at = _utc_now()
    with _LOCK, _connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO support_tickets
              (ticket_id, summary, category, department, campus, status, user_note, created_at)
            VALUES (?, ?, ?, ?, ?, 'Open', ?, ?)
            """,
            (ticket_id, summary.strip(), category.strip(), department.strip(), campus.strip(), user_note, created_at),
        )
        conn.execute(
            "INSERT INTO audit_logs (actor, action, target, created_at) VALUES (?, ?, ?, ?)",
            ("student_guest", "ticket_created", ticket_id, created_at),
        )
    return {
        "ticket_id": ticket_id,
        "summary": summary.strip(),
        "category": category.strip(),
        "department": department.strip(),
        "campus": campus.strip(),
        "status": "Open",
        "created_at": created_at,
    }


def list_tickets(limit: int = 50, db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM support_tickets ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


def record_feedback(
    query: str,
    rating: str,
    language: str = "Auto",
    comment: str | None = None,
    db_path: Path = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    init_db(db_path)
    created_at = _utc_now()
    with _LOCK, _connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO feedback_events (query, rating, language, comment, created_at) VALUES (?, ?, ?, ?, ?)",
            (query.strip(), rating, language, comment, created_at),
        )
    return {"id": cur.lastrowid, "rating": rating, "created_at": created_at}


def record_unanswered(
    query: str, language: str = "Auto", campus: str | None = None, db_path: Path = DEFAULT_DB_PATH
) -> None:
    init_db(db_path)
    with _LOCK, _connect(db_path) as conn:
        conn.execute(
            "INSERT INTO unanswered_queries (query, language, campus, created_at) VALUES (?, ?, ?, ?)",
            (query.strip(), language, campus, _utc_now()),
        )


def get_analytics(db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any]:
    init_db(db_path)
    with _connect(db_path) as conn:
        ticket_total = conn.execute("SELECT COUNT(*) FROM support_tickets").fetchone()[0]
        tickets_by_status = {
            row["status"]: row["cnt"]
            for row in conn.execute(
                "SELECT status, COUNT(*) AS cnt FROM support_tickets GROUP BY status"
            ).fetchall()
        }
        feedback_counts = {
            row["rating"]: row["cnt"]
            for row in conn.execute(
                "SELECT rating, COUNT(*) AS cnt FROM feedback_events GROUP BY rating"
            ).fetchall()
        }
        unanswered = [
            dict(r)
            for r in conn.execute(
                "SELECT id, query, language, campus, created_at FROM unanswered_queries ORDER BY created_at DESC LIMIT 20"
            ).fetchall()
        ]
        recent_audit = [
            dict(r)
            for r in conn.execute(
                "SELECT actor, action, target, created_at FROM audit_logs ORDER BY created_at DESC LIMIT 20"
            ).fetchall()
        ]
    return {
        "tickets_total": ticket_total,
        "tickets_by_status": tickets_by_status,
        "feedback_up": feedback_counts.get("up", 0),
        "feedback_down": feedback_counts.get("down", 0),
        "unanswered_count": len(unanswered),
        "unanswered_recent": unanswered,
        "audit_recent": recent_audit,
    }
