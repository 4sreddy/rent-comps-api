import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.auth import create_api_key, hash_key
from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import ApiKey

client = TestClient(app)


@pytest.fixture(autouse=True)
def use_real_auth(skip_api_key):
    app.dependency_overrides.clear()


@pytest.fixture
def key():
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        new_key = create_api_key(session, "test")
        yield new_key
        session.delete(find_key(session, new_key))
        session.commit()


def find_key(session, key):
    return session.scalar(select(ApiKey).where(ApiKey.key_hash == hash_key(key)))


def test_missing_key_is_rejected():
    response = client.get("/v1/metros")

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing X-API-Key header"


def test_wrong_key_is_rejected():
    response = client.get("/v1/metros", headers={"X-API-Key": "wrong"})

    assert response.status_code == 401


def test_valid_key_is_accepted(key):
    response = client.get("/v1/metros", headers={"X-API-Key": key})

    assert response.status_code == 200


def test_deactivated_key_is_rejected(key):
    with SessionLocal() as session:
        find_key(session, key).is_active = False
        session.commit()

    response = client.get("/v1/metros", headers={"X-API-Key": key})

    assert response.status_code == 401


def test_health_needs_no_key():
    assert client.get("/health").status_code == 200


def test_every_data_endpoint_needs_a_key():
    paths = [
        "/v1/metros",
        "/v1/metros/12420/rent-trend",
        "/v1/metros/12420/forecast",
        "/v1/rankings",
        "/v1/compare?metros=12420,19100",
    ]

    for path in paths:
        assert client.get(path).status_code == 401