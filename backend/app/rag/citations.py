"""Phase 03 — Citation extraction, validation, and safe abstention helpers."""

from __future__ import annotations

import re
from typing import Any

CITATION_PATTERN = re.compile(r"\[(\d+)\]")


def extract_citation_numbers(answer_text: str) -> list[int]:
    seen: set[int] = set()
    ordered: list[int] = []
    for match in CITATION_PATTERN.finditer(answer_text):
        num = int(match.group(1))
        if num not in seen:
            seen.add(num)
            ordered.append(num)
    return ordered


def validate_citations(
    answer_text: str, retrieved_sources: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], list[int]]:
    """Return (valid_citations, invalid_citation_numbers) checked against retrieved evidence."""
    valid_citations: list[dict[str, Any]] = []
    invalid_numbers: list[int] = []
    max_idx = len(retrieved_sources)

    for num in extract_citation_numbers(answer_text):
        if 1 <= num <= max_idx:
            src = retrieved_sources[num - 1]
            valid_citations.append(
                {
                    "index": num,
                    "doc_id": src.get("doc_id"),
                    "title": src.get("title"),
                    "source_url": src.get("source_url"),
                    "campus": src.get("campus"),
                    "category": src.get("category"),
                    "page_number": src.get("page_number"),
                    "retrieval_date": src.get("retrieval_date"),
                    "excerpt": str(src.get("text", ""))[:320],
                    "score": src.get("score"),
                }
            )
        else:
            invalid_numbers.append(num)
    return valid_citations, invalid_numbers


def abstention_message(language: str = "Auto") -> str:
    messages = {
        "தமிழ்": (
            "மன்னிக்கவும், தற்போது சேகரிக்கப்பட்ட அதிகாரப்பூர்வ பொது ஆவணங்களில் இந்தக் கேள்விக்கான "
            "உறுதிப்படுத்தப்பட்ட தகவல் இல்லை. தவறான தகவலை வழங்காமல், அதிகாரப்பூர்வ பல்கலைக்கழக "
            "அலுவலகத்தைத் தொடர்பு கொள்ள அல்லது ஆதரவு டிக்கெட் பதிவு செய்ய பரிந்துரைக்கிறேன்."
        ),
        "తెలుగు": (
            "క్షమించండి, ప్రస్తుతం సేకరించిన అధికారిక పబ్లిక్ పత్రాలలో ఈ ప్రశ్నకు సంబంధించిన "
            "ధృవీకరించబడిన సమాచారం లేదు. దయచేసి అధికారిక విశ్వవిద్యాలయ కార్యాలయాన్ని సంప్రదించండి "
            "లేదా సపోర్ట్ టికెట్ నమోదు చేయండి."
        ),
        "हिन्दी": (
            "क्षमा करें, अभी हमारे पास एकत्रित आधिकारिक सार्वजनिक दस्तावेज़ों में इस प्रश्न का "
            "सत्यापित उत्तर उपलब्ध नहीं है। कृपया आधिकारिक विश्वविद्यालय कार्यालय से संपर्क करें "
            "या सहायता टिकट बनाएं।"
        ),
    }
    return messages.get(
        language,
        "I don't have verified evidence for that in the currently collected official public "
        "Saveetha / SIMATS documents. Rather than guessing, please check with the official "
        "university office or upload the approved circular via Admin once available.",
    )
