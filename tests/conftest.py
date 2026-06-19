import threading
import time
from copy import deepcopy

import pytest
from selenium import webdriver

from server import (
    app as original_app,
    load_bookings,
    load_clubs,
    load_competitions,
)
from storage import save_bookings, save_clubs, save_competitions


@pytest.fixture
def app():
    original_app.testing = True
    return original_app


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
    """Patch global server variables with test copies.
    Mocks all persistence functions to avoid side effects.
    Returns data copies.
    """
    clubs_copy = deepcopy(test_clubs)
    competitions_copy = deepcopy(test_competitions)

    mocker.patch("server.clubs", clubs_copy)
    mocker.patch("server.competitions", competitions_copy)

    mocker.patch("services.save_clubs", return_value=None)
    mocker.patch("services.save_competitions", return_value=None)
    mocker.patch("services.save_bookings", return_value=None)

    return {"clubs": clubs_copy, "competitions": competitions_copy}


@pytest.fixture
def persistence_data(tmp_path, mocker, test_clubs, test_competitions):
    """Setup isolated test environment with:
    - Temporary JSON files
    - Patched persistence functions
    - Consistent initial state
    Returns dict of loaded test data.
    """
    clubs_path = tmp_path / "clubs.json"
    competitions_path = tmp_path / "competitions.json"
    bookings_path = tmp_path / "bookings.json"
    save_clubs(test_clubs, clubs_path)
    save_competitions(test_competitions, competitions_path)
    clubs = load_clubs(clubs_path)
    competitions = load_competitions(competitions_path)

    mocker.patch("server.clubs", clubs)
    mocker.patch("server.competitions", competitions)

    mocker.patch("services.save_clubs", lambda x: save_clubs(x, clubs_path))
    mocker.patch(
        "services.save_competitions", lambda x: save_competitions(x, competitions_path)
    )
    mocker.patch("services.save_bookings", lambda x: save_bookings(x, bookings_path))
    mocker.patch("server.load_bookings", lambda: load_bookings(bookings_path))

    return {"clubs": clubs, "competitions": competitions}


@pytest.fixture
def live_server():
    """Run Flask app in background thread during tests.
    - Uses non-testing mode for realistic behavior
    - Daemon thread ensures clean test termination
    - 1s delay guarantees server availability
    Yields root URL for Selenium tests.
    """
    original_app.testing = False

    def run():
        original_app.run(
            host="127.0.0.1",
            port=5001,
            use_reloader=False,
            debug=False,
        )

    thread = threading.Thread(target=run)
    thread.daemon = True
    thread.start()

    time.sleep(1)
    yield "http://127.0.0.1:5001"


@pytest.fixture
def browser(live_server):
    browser = webdriver.Firefox()
    browser.get(live_server)
    yield browser
    browser.quit()
