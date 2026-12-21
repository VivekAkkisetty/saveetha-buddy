"""Phase 06 — Verified public campus directory (strictly from collected official sources)."""

from __future__ import annotations

VERIFIED_DIRECTORY: list[dict[str, object]] = [
    {
        "id": "simats-eng-main",
        "name": "SIMATS Engineering (Saveetha School of Engineering)",
        "institution": "SIMATS Engineering",
        "address": "Saveetha Nagar, Thandalam, Chennai - 602 105, Tamil Nadu, India",
        "phone": "1800 123 746287 / 8939994247",
        "whatsapp": "7092180202",
        "email": "admissions.simats@saveetha.com",
        "source_url": "https://simatsengineering.com/contact-us",
        "map_attribution": "OpenStreetMap contributors (verified coordinates pending admin confirmation)",
        "verified_coordinates": None,
    },
    {
        "id": "simats-placements",
        "name": "Centre for Career Development (Placements)",
        "institution": "SIMATS Engineering",
        "address": "Saveetha Nagar, Thandalam, Chennai - 602 105",
        "phone": "89399 77042",
        "email": "placement@simats.com / placement.sse@saveetha.com",
        "source_url": "https://simatsengineering.com/placement",
        "verified_coordinates": None,
    },
    {
        "id": "simats-sail-library",
        "name": "SAIL Central Library (Saveetha Academic Infotech Library)",
        "institution": "SIMATS Deemed University",
        "address": "Saveetha Nagar, Thandalam, Chennai - 602 105",
        "notes": "Inaugurated 2020; digital library facility with 200 internet-connected systems; Autolib 5.0 & Librarika ILS.",
        "source_url": "https://www.saveetha.com/integrated-library-management-system",
        "verified_coordinates": None,
    },
    {
        "id": "simats-slrc-library",
        "name": "Saveetha Learning Resource Center (SLRC)",
        "institution": "SIMATS Engineering",
        "address": "Saveetha School of Engineering building, Thandalam, Chennai - 602 105",
        "notes": "Central engineering library (34,000 books, 40 computer systems reported on official ILMS page).",
        "source_url": "https://www.saveetha.com/integrated-library-management-system",
        "verified_coordinates": None,
    },
    {
        "id": "simats-clarification",
        "name": "General / NIRF Clarification Office",
        "institution": "SIMATS Deemed University",
        "address": "Saveetha Nagar, Thandalam, Kanchipuram - Chennai Rd, Chennai 602105",
        "email": "clarification@saveetha.com",
        "source_url": "https://www.saveetha.com/",
        "verified_coordinates": None,
    },
]
