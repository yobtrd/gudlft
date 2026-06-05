from copy import deepcopy
from datetime import datetime

import pytest

from services import (
    BookingValidationError,
    enrich_competition,
    get_already_booked,
    update_and_save_booking,
    update_or_create_booking_json,
    validate_booking,
)


class TestServices:

    # Validation/calculation

    def test_get_already_booked_sums_places_booked(self):
        bookings = [
            {
                "competition": "Competition test",
                "club": "Club test",
                "places_booked": 5,
            },
            {
                "competition": "Competition test",
                "club": "Club test",
                "places_booked": 3,
            },
            {"competition": "Other comp", "club": "Club test", "places_booked": 10},
        ]
        competition = {"name": "Competition test"}
        club = {"name": "Club test"}

        result = get_already_booked(club, competition, bookings)
        assert result == 8

    def test_get_already_booked_return_0_if_no_file(self):
        bookings = []
        competition = {"name": "Competition test"}
        club = {"name": "Club test"}

        result = get_already_booked(club, competition, bookings)
        assert result == 0

    def test_get_already_booked_ignores_other_clubs_or_comps(self):
        bookings = [
            {"competition": "Comp1", "club": "Club1", "places_booked": 2},
            {"competition": "Comp2", "club": "Club2", "places_booked": 3},
        ]
        competition = {"name": "Comp1"}
        club = {"name": "Club2"}

        result = get_already_booked(club, competition, bookings)
        assert result == 0

    @pytest.fixture()
    def valid_booking_context(self):
        return {
            "club": {"name": "Club test", "points": 20},
            "competition": {
                "name": "Competition test",
                "date": "2100-01-01 00:00:00",
                "places": 20,
            },
            "bookings": [],
        }

    @pytest.fixture
    def mocked_booking_context(self, mocker, valid_booking_context):
        mocker.patch("services.load_bookings", return_value=[])
        mocker.patch("services.get_already_booked", return_value=0)
        mocker.patch(
            "services.current_time", return_value=datetime(2020, 1, 1, 0, 0, 0)
        )
        return deepcopy(valid_booking_context)

    def test_validate_bookings_past_date(self, mocked_booking_context):
        context = mocked_booking_context
        context["competition"]["date"] = "2000-01-01 00:00:00"
        places_required = 5

        with pytest.raises(BookingValidationError) as exc:
            validate_booking(context["club"], context["competition"], places_required)
        assert "That competition is over" in str(exc.value)

    def test_validate_bookings_not_enough_club_points(self, mocked_booking_context):
        context = mocked_booking_context
        context["club"]["points"] = 0
        places_required = 5

        with pytest.raises(BookingValidationError) as exc:
            validate_booking(context["club"], context["competition"], places_required)
        assert "Not enough points" in str(exc.value)

    def test_validate_bookings_not_enough_competition_places(
        self, mocked_booking_context
    ):
        context = mocked_booking_context
        context["competition"]["places"] = 0
        places_required = 5

        with pytest.raises(BookingValidationError) as exc:
            validate_booking(context["club"], context["competition"], places_required)
        assert "There aren't that many places available" in str(exc.value)

    def test_validate_bookings_more_than_12_places(self, mocked_booking_context):
        context = mocked_booking_context
        places_required = 15

        with pytest.raises(BookingValidationError) as exc:
            validate_booking(context["club"], context["competition"], places_required)
        assert "You cannot book more than 12 places per competition" in str(exc.value)

    def test_enrich_competition_add_keys(self, mocker):
        mocker.patch(
            "services.current_time", return_value=datetime(2020, 1, 1, 0, 0, 0)
        )

        future_comp = {"date": "2100-01-01 00:00:00", "places": 5}
        past_comp = {"date": "2000-01-01 00:00:00", "places": 0}

        assert enrich_competition(future_comp) == {
            "date": "2100-01-01 00:00:00",
            "places": 5,
            "has_places": True,
            "is_current": True,
        }

        assert enrich_competition(past_comp) == {
            "date": "2000-01-01 00:00:00",
            "places": 0,
            "has_places": False,
            "is_current": False,
        }

    # Save/update

    def test_update_or_create_booking_json_combines_existing_places(self, mocker):
        bookings_data = [
            {
                "competition": "Competition test",
                "club": "Club test",
                "places_booked": 5,
            }
        ]
        mocker.patch("services.load_bookings", return_value=bookings_data)
        club = {"name": "Club test"}
        competition = {"name": "Competition test"}
        places_required = 5

        update_or_create_booking_json(club, competition, places_required)
        assert bookings_data[0]["places_booked"] == 10

    def test_update_or_create_booking_json_create_new_file_if_none(self, mocker):
        bookings_data = []
        mocker.patch("services.load_bookings", return_value=bookings_data)
        club = {"name": "Club test"}
        competition = {"name": "Competition test"}
        places_required = 5

        update_or_create_booking_json(club, competition, places_required)
        assert bookings_data[0] == {
            "competition": "Competition test",
            "club": "Club test",
            "places_booked": 5,
        }

    def test_update_and_save_bookings_update_club_points_and_comps_places(self, mocker):
        mocker.patch("services.save_clubs")
        mocker.patch("services.save_competitions")
        mocker.patch("services.save_bookings")

        club = {"name": "Club test", "points": 10}
        competition = {"name": "Competition test", "places": 15}
        clubs = [club]
        competitions = [competition]
        bookings = []
        mocker.patch("services.update_or_create_booking_json", return_value=bookings)
        places_required = 5

        update_and_save_booking(club, competition, clubs, competitions, places_required)

        assert club["points"] == 5
        assert competition["places"] == 10

    def test_update_and_save_booking_updates_resources(self, mocker):
        mock_save_clubs = mocker.patch("services.save_clubs")
        mock_save_competitions = mocker.patch("services.save_competitions")
        mock_save_bookings = mocker.patch("services.save_bookings")

        club = {"name": "Club test", "points": 100}
        competition = {"name": "Competition test", "places": 50}
        clubs = [club]
        competitions = [competition]
        bookings = []
        mocker.patch("services.update_or_create_booking_json", return_value=bookings)
        places_required = 10

        update_and_save_booking(club, competition, clubs, competitions, places_required)

        mock_save_clubs.assert_called_once_with(clubs)
        mock_save_competitions.assert_called_once_with(competitions)
        mock_save_bookings.assert_called_once_with(bookings)
