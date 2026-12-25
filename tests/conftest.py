import pytest

from app.auth import require_api_key
from app.main import app


@pytest.fixture(autouse=True)
def skip_api_key():
    app.dependency_overrides[require_api_key] = lambda: None
    yield
    app.dependency_overrides.clear()