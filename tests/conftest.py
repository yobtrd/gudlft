import json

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


@pytest.fixture
def test_clubs():
    with open("tests/fixtures/clubs_test.json") as f:
        return json.load(f)["clubs"]


@pytest.fixture
def test_competitions():
    with open("tests/fixtures/competitions_test.json") as f:
        return json.load(f)["competitions"]


@pytest.fixture
def test_bookings():
    with open("tests/fixtures/bookings_test.json") as f:
        return json.load(f)["bookings"]


@pytest.fixture
def mock_data(mocker, test_clubs, test_competitions):
    mocker.patch("server.clubs", test_clubs)
    mocker.patch("server.competitions", test_competitions)
    mocker.patch("server.save_clubs", return_value=None)
    mocker.patch("server.save_competitions", return_value=None)
    mocker.patch("server.save_bookings", return_value=None)
    return {"clubs": test_clubs, "competitions": test_competitions}
