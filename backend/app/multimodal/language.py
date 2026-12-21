"""Phase 04 — O(n) language detection supporting English, Tamil, Telugu, Hindi, and mixed scripts."""

from __future__ import annotations

import re

_TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
_TELUGU_RE = re.compile(r"[\u0C00-\u0C7F]")
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_LATIN_RE = re.compile(r"[A-Za-z]")

_TANGLISH_HINTS = {"enna", "eppo", "irukku", "irukkum", "venum", "sollu", "enga", "varum", "illai"}
_TENGLISH_HINTS = {"enti", "eppudu", "undi", "kavali", "cheppu", "ekkada", "vasthundi", "ledu"}
_HINGLISH_HINTS = {"kya", "kab", "hai", "nahi", "kaise", "kahan", "chahiye", "batao", "kitna"}


def detect_language(text: str) -> dict[str, object]:
    """Detect script/language without external API calls or heavy local models."""
    if not text or not text.strip():
        return {"code": "auto", "label": "Auto", "mixed": False}

    counts = {
        "ta": len(_TAMIL_RE.findall(text)),
        "te": len(_TELUGU_RE.findall(text)),
        "hi": len(_DEVANAGARI_RE.findall(text)),
    }
    latin_count = len(_LATIN_RE.findall(text))
    dominant_indic = max(counts, key=lambda k: counts[k])
    indic_total = sum(counts.values())

    if indic_total > 0:
        mixed = latin_count > 2
        labels = {"ta": "தமிழ்", "te": "తెలుగు", "hi": "हिन्दी"}
        return {
            "code": dominant_indic,
            "label": labels[dominant_indic],
            "mixed": mixed,
        }

    words = set(re.findall(r"[a-z]+", text.lower()))
    if words & _TANGLISH_HINTS:
        return {"code": "ta-Latn", "label": "தமிழ் (Romanized)", "mixed": True}
    if words & _TENGLISH_HINTS:
        return {"code": "te-Latn", "label": "తెలుగు (Romanized)", "mixed": True}
    if words & _HINGLISH_HINTS:
        return {"code": "hi-Latn", "label": "हिन्दी (Romanized)", "mixed": True}
    return {"code": "en", "label": "English", "mixed": False}
