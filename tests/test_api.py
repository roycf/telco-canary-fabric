import pytest
from fastapi.testclient import TestClient

from canary_fabric.api.app import create_app
from canary_fabric.registry import registry


@pytest.fixture
def client():
    app = create_app()
    with TestClient(app) as c:
        yield c
    registry._canaries.clear()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_list_canaries_seeded(client):
    r = client.get("/api/v1/canaries")
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_ingest_touch_event(client):
    canaries = client.get("/api/v1/canaries").json()
    canary_id = canaries[0]["canary_id"]
    payload = {
        "canary_id": canary_id,
        "canary_type": canaries[0]["canary_type"],
        "tenant": canaries[0]["tenant"],
        "action": "credential_use",
        "actor_type": "workload",
        "source_ip": "10.42.1.1",
        "source_workload": "suspicious-pod",
    }
    r = client.post("/api/v1/events", json=payload)
    assert r.status_code == 201
    alert = r.json()
    assert alert["severity"] == "critical"
    assert "alert_id" in alert

    listed = client.get("/api/v1/alerts")
    assert listed.status_code == 200
    assert any(a["alert_id"] == alert["alert_id"] for a in listed.json())
