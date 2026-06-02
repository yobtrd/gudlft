import json

from server import save_bookings, save_clubs, save_competitions


def test_save_clubs(tmp_path, test_clubs):
    test_file = tmp_path / "clubs_test.json"
    save_clubs(test_clubs, test_file)

    assert json.loads(test_file.read_text())["clubs"] == test_clubs


def test_save_competitions(tmp_path, test_competitions):
    test_file = tmp_path / "competitions_test.json"
    save_competitions(test_competitions, test_file)

    assert json.loads(test_file.read_text())["competitions"] == test_competitions


def test_save_bookings(tmp_path, test_bookings):
    test_file = tmp_path / "bookings_test.json"
    save_bookings(test_bookings, test_file)

    assert json.loads(test_file.read_text())["bookings"] == test_bookings
