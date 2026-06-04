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
    mocker.patch("server.clubs", test_clubs)
    mocker.patch("server.competitions", test_competitions)
    mocker.patch("server.save_clubs", return_value=None)
    mocker.patch("server.save_competitions", return_value=None)
    mocker.patch("server.save_bookings", return_value=None)
    return {"clubs": test_clubs, "competitions": test_competitions}
