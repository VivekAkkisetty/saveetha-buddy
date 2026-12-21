import sys
from pathlib import Path
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.main import app  # noqa: E402

client = TestClient(app)


def test_health_endpoint_ok():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["prototype"] is True
    assert "providers_configured" in data
    assert "X-Request-ID" in resp.headers


def test_sources_summary_endpoint():
    resp = client.get("/api/v1/sources/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["prototype"] is True
    assert isinstance(data["total_records"], int)
