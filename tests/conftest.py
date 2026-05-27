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
    with open("tests/fixtures/clubs_test.json") as f:
        return json.load(f)["clubs"]


@pytest.fixture
def test_competitions():
    with open("tests/fixtures/competitions_test.json") as f:
        return json.load(f)["competitions"]


@pytest.fixture
def mocked_data(mocker, test_clubs, test_competitions):
    mocker.patch("server.clubs", test_clubs)
    mocker.patch("server.competitions", test_competitions)
    return {"clubs": test_clubs, "competitions": test_competitions}
