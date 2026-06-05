from storage import (
    load_bookings,
    save_bookings,
    save_clubs,
    save_competitions,
)
from utils import current_time, parse_date


class BookingValidationError(Exception):
    pass


def get_already_booked(club, competition, bookings):
    return sum(
        b["places_booked"]
        for b in bookings
        if b["club"] == club["name"] and b["competition"] == competition["name"]
    )


def validate_booking(club, competition, places_required):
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
    return {
        **competition,
        "has_places": competition["places"] > 0,
        "is_current": parse_date(competition["date"]) > current_time(),
    }


def update_or_create_booking_json(club, competition, places_required):
    bookings = load_bookings()
    competition_name = competition["name"]
    club_name = club["name"]

    for booking in bookings:
        if booking["club"] == club_name and booking["competition"] == competition_name:
            booking["places_booked"] += places_required
            return bookings

    bookings.append(
        {
            "club": club_name,
            "competition": competition_name,
            "places_booked": places_required,
        }
    )
    return bookings


def update_and_save_booking(club, competition, clubs, competitions, places_required):
    club["points"] -= places_required
    competition["places"] -= places_required
    bookings = update_or_create_booking_json(club, competition, places_required)

    save_clubs(clubs)
    save_competitions(competitions)
    save_bookings(bookings)
