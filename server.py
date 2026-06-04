from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, url_for
from storage import (
    get_club_by_email,
    get_club_by_name,
    get_competition_by_name,
    load_bookings,
    load_clubs,
    load_competitions,
    save_bookings,
    save_clubs,
    save_competitions,
)

app = Flask(__name__)
app.secret_key = "something_special"


class BookingValidationError(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(message)


competitions = load_competitions()
clubs = load_clubs()


def render_welcome_page(club):
    enriched_competitions = [enrich_competition(c) for c in competitions]
    return render_template(
        "welcome.html", club=club, competitions=enriched_competitions
    )


def render_booking_page(club, competition, status_code=200):
    already_booked = get_already_booked(club, competition)
    max_places = calculate_max_booking(club, competition, already_booked)
    return (
        render_template(
            "booking.html", club=club, competition=competition, max_places=max_places
        ),
        status_code,
    )


def validate_booking(club, competition, places_required):
    already_booked = get_already_booked(club, competition)
    competition_date = parse_date(competition["date"])

    if competition_date < datetime.now():
        raise BookingValidationError("That competition is over")
    elif places_required > club["points"]:
        raise BookingValidationError("Not enough points")
    elif places_required > competition["places"]:
        raise BookingValidationError("There aren't that many places available")
    elif places_required + already_booked > 12:
        raise BookingValidationError(
            "You cannot book more than 12 places per competition"
        )


def get_already_booked(club, competition):
    bookings = load_bookings()
    return sum(
        b["places_booked"]
        for b in bookings
        if b["club"] == club["name"] and b["competition"] == competition["name"]
    )


def calculate_max_booking(club, competition, already_booked):
    return min(club["points"], competition["places"], 12 - already_booked)


def enrich_competition(competition):
    return {
        **competition,
        "has_places": competition["places"] > 0,
        "is_current": parse_date(competition["date"]) > datetime.now(),
    }


def parse_date(date):
    return datetime.strptime(date, "%Y-%m-%d %H:%M:%S")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/show_summary", methods=["POST"])
def show_summary():
    email = request.form.get("email")
    try:
        club = get_club_by_email(email, clubs)
        return render_welcome_page(club)
    except (ValueError, LookupError) as e:
        flash(str(e))
        return redirect(url_for("index"))


@app.route("/book/<competition>/<club>")
def book(competition, club):
    try:
        found_club = get_club_by_name(club, clubs)
        found_competition = get_competition_by_name(competition, competitions)
        return render_booking_page(found_club, found_competition)
    except ValueError, LookupError:
        flash("Something went wrong-please try again")
        return render_welcome_page(club)


@app.route("/purchase_places", methods=["POST"])
def purchase_places():
    club = get_club_by_name(request.form.get("club"), clubs)
    competition = get_competition_by_name(request.form.get("competition"), competitions)
    places_required = int(request.form["places"])

    try:
        validate_booking(club, competition, places_required)
        update_and_save_booking(club, competition, places_required)
        flash("Great-booking complete!")
        return render_welcome_page(club)

    except BookingValidationError as e:
        flash(e.message)
        return render_booking_page(club, competition, status_code=403)


def update_and_save_booking(club, competition, places_required):
    club["points"] -= places_required
    competition["places"] -= places_required
    bookings = update_or_create_booking(club, competition, places_required)

    save_clubs(clubs)
    save_competitions(competitions)
    save_bookings(bookings)


def update_or_create_booking(club, competition, places_required):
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


# TODO: Add route for points display


@app.route("/logout")
def logout():
    return redirect(url_for("index"))
