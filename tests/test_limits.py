import logging

from fastapi.testclient import TestClient

from app.auth import require_api_key
from app.database import get_session
from app.limits import RateLimiter, check_rate_limit
from app.main import app
from app.models import ApiKey

client = TestClient(app)


def use_limit(monkeypatch, limit):
    monkeypatch.setattr("app.limits.limiter", RateLimiter(limit))
    app.dependency_overrides[require_api_key] = lambda: ApiKey(id=1, name="tester")
    del app.dependency_overrides[check_rate_limit]


def test_requests_over_the_limit_get_429(monkeypatch):
    use_limit(monkeypatch, 2)

    responses = [client.get("/v1/metros") for _ in range(3)]

    assert [r.status_code for r in responses] == [200, 200, 429]
    assert responses[0].headers["X-RateLimit-Remaining"] == "1"
    assert int(responses[2].headers["Retry-After"]) > 0


def test_each_client_has_its_own_limit():
    limiter = RateLimiter(limit=1)

    assert limiter.hit("a")[0] == 0
    assert limiter.hit("a")[0] == -1
    assert limiter.hit("b")[0] == 0


def test_limit_resets_after_the_window(monkeypatch):
    clock = [100.0]
    monkeypatch.setattr("app.limits.time.monotonic", lambda: clock[0])
    limiter = RateLimiter(limit=1, seconds=60)
    limiter.hit("a")

    clock[0] += 61

    assert limiter.hit("a")[0] == 0


def test_data_is_cacheable_but_errors_are_not():
    assert "max-age=3600" in client.get("/v1/metros").headers["Cache-Control"]
    assert "Cache-Control" not in client.get("/v1/metros/99999/forecast").headers


def test_requests_are_logged_with_an_id(caplog):
    with caplog.at_level(logging.INFO, logger="rent_comps_api"):
        response = client.get("/health")

    assert response.headers["X-Request-ID"] in caplog.text
    assert "path=/health status=200" in caplog.text


def test_crash_returns_clean_error():
    def broken_session():
        raise RuntimeError("secret database details")

    app.dependency_overrides[get_session] = broken_session

    response = client.get("/v1/metros")

    assert response.status_code == 500
    assert response.headers["X-Request-ID"] in response.json()["detail"]
    assert "secret" not in response.text