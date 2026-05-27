import pytest
import json

from server import app as original_app


@pytest.fixture
def app():
    original_app.testing = True
    yield original_app


@pytest.fixture
def client(app):
    with app.test_client() as client:
        yield client


@pytest.fixture
def test_clubs():
    with open("tests/fixtures/clubs.json") as f:
        return json.load(f)["clubs"]


@pytest.fixture
def test_competitions():
    with open("tests/fixtures/competitions.json") as f:
        return json.load(f)["competitions"]
