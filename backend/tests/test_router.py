from fastapi.testclient import TestClient
from app.main import app
from app.router_engine import route_request

client = TestClient(app)


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_simple_request_chooses_small():
    out = route_request("Résume cet e-mail client en 3 lignes", threshold=85, eu_only=True, lang="fr")
    assert out["complexity"] == "low"
    assert out["chosen"]["id"] == "small"


def test_code_request_threshold_78_chooses_medium():
    out = route_request("Écris le code d'un site web pour mon entreprise de bonbons", threshold=78, eu_only=True, lang="fr")
    assert out["complexity"] == "high"
    assert out["chosen"]["id"] == "medium"


def test_route_endpoint_and_logs():
    res = client.post("/route", json={"prompt": "Écris un script SQL", "threshold": 85, "eu_only": True, "lang": "fr"})
    assert res.status_code == 200
    assert res.json()["chosen"]["id"] == "large"
    logs_res = client.get("/logs")
    assert len(logs_res.json()) >= 1
