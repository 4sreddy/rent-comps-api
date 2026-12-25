import pytest

from app.auth import require_api_key
from app.limits import check_rate_limit
from app.main import app


@pytest.fixture(autouse=True)
def skip_api_key():
    app.dependency_overrides[require_api_key] = lambda: None
    app.dependency_overrides[check_rate_limit] = lambda: None
    yield
    app.dependency_overrides.clear()