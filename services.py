from storage import (
    load_bookings,
    save_bookings,
    save_clubs,
    save_competitions,
)
from utils import current_time, parse_date


class BookingValidationError(Exception):
    """Custom exception for booking validation failures."""

    pass


def get_already_booked(club, competition, bookings):
    """Calculate total places already booked by club for given competition."""
    return sum(
        b["places_booked"]
        for b in bookings
        if b["club"] == club["id"] and b["competition"] == competition["id"]
    )


def validate_booking(club, competition, places_required):
    """Validate booking request against business rules.
    Checks:
    - Competition date validity
    - Club points sufficiency
    - Competition places availability
    - Maximum 12 places per competition per club

    Raises:
        BookingValidationError: With specific failure reason
    """
    bookings = load_bookings()
    already_booked = get_already_booked(club, competition, bookings)
    competition_date = parse_date(competition["date"])

    if competition_date < current_time():
        raise BookingValidationError("That competition is over")
    elif places_required > club["points"]:
        raise BookingValidationError("Not enough points")
    elif places_required > competition["places"]:
        raise BookingValidationError("There aren't that many places available")
    elif places_required + already_booked > 12:
        raise BookingValidationError(
            "You cannot book more than 12 places per competition"
        )


def enrich_competition(competition):
    """Returns new dict with computed fields (has_places, is_current)."""
    return {
        **competition,
        "has_places": competition["places"] > 0,
        "is_current": parse_date(competition["date"]) > current_time(),
    }


def update_booking_json(club, competition, places_required):
    """Create new booking entry with current timestamp.
    Returns updated bookings list.
    """
    bookings = load_bookings()
    competition_id = competition["id"]
    club_id = club["id"]
    date = current_time().strftime("%Y-%m-%d %H:%M:%S")

    bookings.append(
        {
            "club": club_id,
            "competition": competition_id,
            "places_booked": places_required,
            "date_booked": date,
        }
    )
    return bookings


def update_and_save_booking(club, competition, clubs, competitions, places_required):
    """Persist booking changes across all datasets.
    Updates:
    - Club points
    - Competition places
    - Booking records
    Saves all modified data to JSON files.
    """
    club["points"] -= places_required
    competition["places"] -= places_required
    bookings = update_booking_json(club, competition, places_required)
    save_clubs(clubs)
    save_competitions(competitions)
    save_bookings(bookings)
