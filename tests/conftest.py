from copy import deepcopy

import pytest

from server import app as original_app
from server import load_bookings, load_clubs, load_competitions


@pytest.fixture
def sample_club():
    return {"name": "Sample Club", "points": "20"}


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
    return load_clubs("tests/fixtures/clubs_test.json")


@pytest.fixture
def test_competitions():
    return load_competitions("tests/fixtures/competitions_test.json")


@pytest.fixture
def test_bookings():
    return load_bookings("tests/fixtures/bookings_test.json")


@pytest.fixture
def mock_data(mocker, test_clubs, test_competitions):
    clubs_copy = deepcopy(test_clubs)
    competitions_copy = deepcopy(test_competitions)

    mocker.patch("server.clubs", clubs_copy)
    mocker.patch("server.competitions", competitions_copy)

    mocker.patch("services.save_clubs", return_value=None)
    mocker.patch("services.save_competitions", return_value=None)
    mocker.patch("services.save_bookings", return_value=None)

    return {"clubs": clubs_copy, "competitions": competitions_copy}
