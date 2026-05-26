import pytest

from server import app as original_app


@pytest.fixture
def app():
    original_app.testing = True
    yield original_app


@pytest.fixture
def client(app):
    with app.test_client() as client:
        yield client
