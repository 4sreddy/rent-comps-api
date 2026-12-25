from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_filter_by_state():
    response = client.get("/v1/metros?state=tx")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 4
    assert body["items"][0]["name"] == "Austin, TX"


def test_pages_do_not_overlap():
    first = client.get("/v1/metros?limit=5&offset=0").json()
    second = client.get("/v1/metros?limit=5&offset=5").json()

    assert first["total"] == 50
    assert len(first["items"]) == 5
    assert first["items"][-1]["name"] < second["items"][0]["name"]


def test_limit_too_large_is_rejected():
    response = client.get("/v1/metros?limit=500")

    assert response.status_code == 422