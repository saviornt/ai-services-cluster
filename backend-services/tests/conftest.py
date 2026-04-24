import os
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def set_testing_environment():
    os.environ["TESTING"] = "true"
    yield
    if "TESTING" in os.environ:
        del os.environ["TESTING"]


@pytest.fixture
def client():
    return TestClient(app)


# === Mock Redis and MongoDB ===
@pytest.fixture(autouse=True)
def mock_external_services():
    """Automatically mock Redis and MongoDB for all tests."""
    with (
        patch("app.main.get_redis", return_value=None),
        patch("app.main.get_db", return_value=None),
    ):
        yield
