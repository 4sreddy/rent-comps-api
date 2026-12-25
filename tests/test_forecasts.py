from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_forecast_returns_both_models():
    response = client.get("/v1/metros/12420/forecast")

    assert response.status_code == 200
    body = response.json()
    assert body["metro"]["name"] == "Austin, TX"
    assert body["as_of"] < body["forecast_for"]
    assert "naive_forecast_pct" in body
    assert "boosting_forecast_pct" in body


def test_naive_forecast_equals_current_rent_growth():
    forecast = client.get("/v1/metros/12420/forecast").json()
    trend = client.get(
        f"/v1/metros/12420/rent-trend?start={forecast['as_of']}"
    ).json()

    current_growth = trend["items"][0]["rent_yoy_pct"]
    assert abs(forecast["naive_forecast_pct"] - current_growth) < 0.01


def test_forecast_for_unknown_metro_returns_404():
    response = client.get("/v1/metros/99999/forecast")

    assert response.status_code == 404


def test_rankings_are_highest_first():
    body = client.get("/v1/rankings?limit=50").json()

    forecasts = [item["forecast_pct"] for item in body["items"]]
    assert body["total"] == 50
    assert body["items"][0]["rank"] == 1
    assert forecasts == sorted(forecasts, reverse=True)


def test_rankings_filter_by_label():
    body = client.get("/v1/rankings?model=boosting&label=underweight").json()

    assert body["model"] == "boosting"
    assert body["total"] == 17
    assert all(item["label"] == "underweight" for item in body["items"])
    assert body["items"][0]["rank"] > 1


def test_unknown_model_is_rejected():
    response = client.get("/v1/rankings?model=magic")

    assert response.status_code == 422