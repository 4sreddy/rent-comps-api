from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_date_range_returns_each_month():
    response = client.get(
        "/v1/metros/12420/rent-trend?start=2024-01-01&end=2024-12-01"
    )

    assert response.status_code == 200
    body = response.json()
    assert body["metro"]["name"] == "Austin, TX"
    assert body["total"] == 12
    assert body["items"][0]["month"] == "2024-01-01"
    assert body["items"][0]["rent"] > 0


def test_missing_rent_is_null_not_zero():
    response = client.get(
        "/v1/metros/12420/rent-trend?start=2010-01-01&end=2010-01-01"
    )

    assert response.json()["items"][0]["rent"] is None


def test_unknown_metro_returns_404():
    response = client.get("/v1/metros/99999/rent-trend")

    assert response.status_code == 404


def test_end_before_start_is_rejected():
    response = client.get(
        "/v1/metros/12420/rent-trend?start=2024-06-01&end=2024-01-01"
    )

    assert response.status_code == 422