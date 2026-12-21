import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.agent.router import route_query  # noqa: E402
from app.main import app  # noqa: E402
from app.multimodal.language import detect_language  # noqa: E402
from app.multimodal.validators import validate_upload  # noqa: E402
from app.state_store import create_ticket, get_analytics, record_feedback  # noqa: E402

client = TestClient(app)


def test_language_detection_multilingual_and_mixed():
    assert detect_language("What are the fees?")["code"] == "en"
    assert detect_language("விடுதி நேரம் என்ன?")["code"] == "ta"
    assert detect_language("హాస్టల్ వివరాలు చెప్పండి")["code"] == "te"
    assert detect_language("छात्रावास के नियम क्या हैं?")["code"] == "hi"
    assert detect_language("Library eppo varai irukkum?")["code"] == "ta-Latn"
    assert detect_language("Hostel AC repair என்ன?")["mixed"] is True


def test_upload_validation_magic_bytes_and_limits():
    valid_png = b"\x89PNG\r\n\x1a\n" + b"0" * 32
    assert validate_upload(valid_png, "image/png").ok is True
    spoofed = b"NOTAPNG" + b"0" * 32
    assert validate_upload(spoofed, "image/png").ok is False
    oversized = b"\x89PNG\r\n\x1a\n" + b"0" * (6 * 1024 * 1024)
    assert validate_upload(oversized, "image/png").ok is False
    assert validate_upload(b"data", "application/x-msdownload").ok is False


def test_agent_router_bounded_intents_and_clarification():
    assert route_query("hi").needs_clarification is True
    assert route_query("My hostel AC is broken, raise a complaint").intent == "support"
    assert route_query("SIMSAT 2027 admissions eligibility").intent == "admissions"
    assert route_query("Where is the campus address and bus route").intent == "navigation"


def test_ticket_requires_explicit_confirmation_and_persists(tmp_path: Path):
    res = client.post(
        "/api/v1/tickets",
        json={"summary": "AC not working in B412", "category": "Hostel", "confirmed": False},
    )
    assert res.status_code == 400

    db = tmp_path / "state.db"
    t = create_ticket("AC issue B412", "Hostel", db_path=db)
    assert t["ticket_id"].startswith("SB-")
    record_feedback("admissions", "up", "English", db_path=db)
    stats = get_analytics(db_path=db)
    assert stats["tickets_total"] == 1
    assert stats["feedback_up"] == 1


def test_directory_and_admin_analytics_endpoints():
    d = client.get("/api/v1/campus/directory")
    assert d.status_code == 200
    assert len(d.json()["locations"]) >= 4

    a = client.get("/api/v1/admin/analytics")
    assert a.status_code == 200
    assert a.json()["corpus"]["total_records"] >= 1
