import json

import pytest

from storage import (
    get_club_by_email,
    get_club_by_name,
    get_competition_by_name,
    load_bookings,
    load_clubs,
    load_competitions,
    load_json,
    save_bookings,
    save_clubs,
    save_competitions,
    save_json,
)


class TestStorage:

    # Test json

    def test_load_json_valid_file(self, tmp_path):
        test_file = tmp_path / "test_valid_file.json"
        test_file.write_text('{"data": "value"}')

        result = load_json(test_file)
        assert result == {"data": "value"}

    def test_load_json_empty_file(self, tmp_path):
        test_file = tmp_path / "test_empty_file.json"

        result = load_json(test_file)
        assert result == {}

    def test_load_json_malformed_file(self, tmp_path):
        test_file = tmp_path / "test_bad_file.json"
        test_file.write_text("{invalid}")

        result = load_json(test_file)
        assert result == {}

    def test_save_json_writes_file(self, tmp_path):
        test_path = tmp_path / "test_valid_file.json"
        test_data_to_save = [{"data": "value"}]

        save_json(test_path, "test_key", test_data_to_save)
        saved_data = json.loads(test_path.read_text())
        assert saved_data["test_key"] == test_data_to_save

    # test bookings

    def test_load_bookings_reads_file_correctly(self, tmp_path):
        test_file = tmp_path / "bookings_read.json"
        test_file.write_text(
            '{"bookings": [{"competition": "Competition test", "places_booked": "5"}]}'
        )

        assert load_bookings(test_file)[0]["competition"] == "Competition test"

    def test_load_bookings_converts_places_booked_in_int(self, tmp_path):
        test_file = tmp_path / "bookings_convert.json"
        test_file.write_text(
            '{"bookings": [{"competition": "Competition test", "places_booked": "5"}]}'
        )

        assert load_bookings(test_file)[0]["places_booked"] == 5

    def test_load_bookings_returns_empty_list_if_file_missing(self, tmp_path):
        missing_file = tmp_path / "does_not_exist.json"

        result = load_bookings(missing_file)

        assert result == []

    def test_save_bookings_writes_file_correctly(self, tmp_path):
        test_path = tmp_path / "bookings_write.json"
        test_booking = [{"competition": "Competition test", "places_booked": 5}]

        save_bookings(test_booking, test_path)
        saved_data = json.loads(test_path.read_text())
        assert saved_data["bookings"][0]["competition"] == "Competition test"

    def test_save_bookings_converts_places_booked_in_str(self, tmp_path):
        test_path = tmp_path / "bookings_write.json"
        test_booking = [{"competition": "Competition test", "places_booked": 5}]

        save_bookings(test_booking, test_path)
        saved_data = json.loads(test_path.read_text())
        assert saved_data["bookings"][0]["places_booked"] == "5"

    # Test clubs

    def test_load_clubs_reads_file_correctly(self, tmp_path):
        test_file = tmp_path / "clubs_read.json"
        test_file.write_text('{"clubs": [{"name": "Club test", "points": "10"}]}')

        assert load_clubs(test_file)[0]["name"] == "Club test"

    def test_load_clubs_converts_points_in_int(self, tmp_path):
        test_file = tmp_path / "clubs_convert.json"
        test_file.write_text('{"clubs": [{"name": "Club test", "points": "10"}]}')

        assert load_clubs(test_file)[0]["points"] == 10

    def test_save_clubs_writes_file_correctly(self, tmp_path):
        test_path = tmp_path / "clubs_write.json"
        test_club = [{"name": "Club test", "points": 10}]

        save_clubs(test_club, test_path)
        saved_data = json.loads(test_path.read_text())
        assert saved_data["clubs"][0]["name"] == "Club test"

    def test_save_clubs_converts_points_in_str(self, tmp_path):
        test_path = tmp_path / "clubs_convert.json"
        test_club = [{"name": "Club test", "points": 10}]

        save_clubs(test_club, test_path)
        saved_data = json.loads(test_path.read_text())
        assert saved_data["clubs"][0]["points"] == "10"

    # Test competitions

    def test_load_competitions_reads_file_correctly(self, tmp_path):
        test_file = tmp_path / "competitions_read.json"
        test_file.write_text(
            '{"competitions": [{"name": "Competition test", "places": "15"}]}'
        )

        assert load_competitions(test_file)[0]["name"] == "Competition test"

    def test_load_competitions_converts_places_in_int(self, tmp_path):
        test_file = tmp_path / "competitions_convert.json"
        test_file.write_text(
            '{"competitions": [{"name": "Competition test", "places": "15"}]}'
        )

        assert load_competitions(test_file)[0]["places"] == 15

    def test_save_competitions_writes_file_correctly(self, tmp_path):
        test_path = tmp_path / "competitions_write.json"
        test_competition = [{"name": "Competition test", "places": 15}]

        save_competitions(test_competition, test_path)
        saved_data = json.loads(test_path.read_text())
        assert saved_data["competitions"][0]["name"] == "Competition test"

    def test_save_competitions_converts_places_in_str(self, tmp_path):
        test_path = tmp_path / "competitions_convert.json"
        test_competition = [{"name": "Competition test", "places": 15}]

        save_competitions(test_competition, test_path)
        saved_data = json.loads(test_path.read_text())
        assert saved_data["competitions"][0]["places"] == "15"

    # Test get

    def test_get_club_by_email_valid(self):
        clubs = [
            {"name": "Club test1", "email": "valid1@test.com"},
            {"name": "Club test2", "email": "valid2@test.com"},
        ]

        result = get_club_by_email("valid1@test.com", clubs)
        assert result["name"] == "Club test1"

    def test_get_club_by_email_invalid(self):
        club = [{"name": "Club test", "email": "valid@test.com"}]

        with pytest.raises(LookupError) as exc:
            get_club_by_email("invalid@test.com", club)
        assert "Sorry, that email wasn't found" in str(exc.value)

    def test_get_club_by_mail_empty(self):
        club = []
        with pytest.raises(ValueError) as exc:
            get_club_by_email("", club)
        assert "Email cannot be empty" in str(exc.value)

    def test_get_club_by_name_valid(self):
        clubs = [{"name": "Club test1"}, {"name": "Club test2"}]

        result = get_club_by_name("Club test1", clubs)
        assert result["name"] == "Club test1"

    def test_get_club_by_name_invalid(self):
        club = [{"name": "Club test1"}]

        result = get_club_by_name("Club test2", club)
        assert result is None

    def test_get_competition_by_name_valid(self):
        competitions = [
            {"name": "Competition test1"},
            {"name": "Competition test2"},
        ]

        result = get_competition_by_name("Competition test1", competitions)
        assert result["name"] == "Competition test1"

    def test_get_competition_by_name_invalid(self):
        competition = [{"name": "Competition test1"}]

        result = get_competition_by_name("Competition test2", competition)
        assert result is None
