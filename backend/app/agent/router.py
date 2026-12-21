"""Phase 06 — Bounded, testable intent & campus router (no unrestricted autonomous actions)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.multimodal.language import detect_language

_ROUTES: list[tuple[str, set[str]]] = [
    (
        "support",
        {
            "complaint", "broken", "repair", "ticket", "issue", "problem",
            "grievance", "ragging", "posh", "ac", "leak", "wifi", "maintenance",
            "பழுது", "புகார்", "ఫిర్యాదు", "शिकायत",
        },
    ),
    (
        "navigation",
        {
            "where", "map", "location", "directions", "address", "campus",
            "reach", "route", "navigate", "building", "parking", "bus",
            "இடம்", "చిరునామా", "पता",
        },
    ),
    (
        "admissions",
        {
            "admission", "admissions", "apply", "simsat", "eligibility",
            "scholarship", "counseling", "counselling", "cutoff", "seat", "join",
        },
    ),
    (
        "academics",
        {
            "course", "courses", "btech", "mtech", "phd", "cse", "ece", "bme",
            "it", "department", "program", "programs", "dual", "flexilearn",
            "exam", "syllabus", "lab", "research", "library", "sail", "slrc",
        },
    ),
]


@dataclass(frozen=True)
class RouteDecision:
    intent: str
    confidence: str
    campus_hint: str | None
    needs_clarification: bool
    clarification_options: list[str]
    language: dict[str, object]
    suggested_category: str | None

    def to_dict(self) -> dict[str, object]:
        return {
            "intent": self.intent,
            "confidence": self.confidence,
            "campus_hint": self.campus_hint,
            "needs_clarification": self.needs_clarification,
            "clarification_options": self.clarification_options,
            "language": self.language,
            "suggested_category": self.suggested_category,
        }


def _infer_campus(text_low: str) -> str | None:
    if any(k in text_low for k in ("simats engineering", "sse", "school of engineering")):
        return "SIMATS Engineering"
    if any(k in text_low for k in ("deemed", "simats university", "university")):
        return "SIMATS Deemed University"
    if re.search(r"\bsec\b", text_low) or "saveetha engineering college" in text_low:
        return "Saveetha Engineering College (SEC)"
    return None


def route_query(query: str, selected_campus: str | None = None) -> RouteDecision:
    cleaned = (query or "").strip()
    lang = detect_language(cleaned)
    low = cleaned.lower()
    tokens = set(re.findall(r"[a-z0-9\u0B80-\u0BFF\u0C00-\u0C7F\u0900-\u097F]+", low))
    campus_hint = _infer_campus(low) or (selected_campus or None)

    if len(cleaned) < 4:
        return RouteDecision(
            intent="clarify",
            confidence="low",
            campus_hint=campus_hint,
            needs_clarification=True,
            clarification_options=[
                "Admissions & SIMSAT 2027",
                "Engineering Courses & Departments",
                "SAIL & SLRC Library",
                "Placements & Contacts",
                "Raise a Support Ticket",
            ],
            language=lang,
            suggested_category=None,
        )

    best_intent = "knowledge"
    best_hits = 0
    for intent, keywords in _ROUTES:
        hits = len(tokens & keywords)
        if hits > best_hits:
            best_hits = hits
            best_intent = intent

    category_map = {
        "admissions": "admissions",
        "academics": "courses",
        "support": "hostel" if "hostel" in tokens or "ac" in tokens else "contacts",
        "navigation": "transport" if "bus" in tokens else "contacts",
        "knowledge": None,
    }

    if best_intent == "knowledge" and best_hits == 0:
        return RouteDecision(
            intent="knowledge",
            confidence="medium",
            campus_hint=campus_hint,
            needs_clarification=False,
            clarification_options=[],
            language=lang,
            suggested_category=None,
        )

    return RouteDecision(
        intent=best_intent,
        confidence="high" if best_hits >= 2 else "medium",
        campus_hint=campus_hint,
        needs_clarification=False,
        clarification_options=[],
        language=lang,
        suggested_category=category_map.get(best_intent),
    )
