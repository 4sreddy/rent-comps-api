import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_compare_keeps_the_order_requested():
    response = client.get("/v1/compare?metros=19100,12420")

    assert response.status_code == 200
    names = [item["metro"]["name"] for item in response.json()["items"]]
    assert names == ["Dallas, TX", "Austin, TX"]


def test_five_year_change_matches_rent_history():
    body = client.get("/v1/compare?metros=12420,19100").json()
    austin = body["items"][0]
    year, rest = body["as_of"].split("-", 1)
    start = f"{int(year) - 5}-{rest}"
    trend = client.get(f"/v1/metros/12420/rent-trend?start={start}").json()

    old_rent = trend["items"][0]["rent"]
    expected = (austin["rent"] / old_rent - 1) * 100
    assert austin["rent_change_5y_pct"] == pytest.approx(expected, abs=0.01)


def test_unknown_metro_is_named_in_the_error():
    response = client.get("/v1/compare?metros=12420,99999")

    assert response.status_code == 404
    assert "99999" in response.json()["detail"]


@pytest.mark.parametrize(
    "metros", ["12420", "12420,12420", "12420,19100,26420,41700,12060,12580"]
)
def test_wrong_number_of_metros_is_rejected(metros):
    response = client.get(f"/v1/compare?metros={metros}")

    assert response.status_code == 422