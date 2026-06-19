import os

from flask import Flask, flash, redirect, render_template, request, url_for

from services import (
    BookingValidationError,
    enrich_competition,
    get_already_booked,
    update_and_save_booking,
    validate_booking,
)
from storage import (
    get_club_by_email,
    get_club_by_id,
    get_competition_by_id,
    load_bookings,
    load_clubs,
    load_competitions,
)

app = Flask(__name__)
app.secret_key = "something_special"

# Load test-specific data for Locust performance tests
if os.getenv("APP_ENV") == "locust":
    competitions = load_competitions("tests/fixtures/competitions_test.json")
    clubs = load_clubs("tests/fixtures/clubs_test.json")
else:
    competitions = load_competitions()
    clubs = load_clubs()


def render_welcome_page(club):
    """Prepares booking-ready competition data for frontend."""
    enriched_competitions = [enrich_competition(c) for c in competitions]
    return render_template(
        "welcome.html", club=club, competitions=enriched_competitions
    )


def render_booking_page(club, competition, status_code=200):
    """Computes booking limits before template rendering."""
    bookings = load_bookings()
    already_booked = get_already_booked(club, competition, bookings)
    max_places = min(club["points"], competition["places"], 12 - already_booked)
    return (
        render_template(
            "booking.html",
            club=club,
            competition=competition,
            max_places=max_places,
            already_booked=already_booked,
        ),
        status_code,
    )


@app.route("/")
def index():
    """Display login form and point board link.
    Single entry point with email field.
    """
    return render_template("index.html")


@app.route("/show_summary", methods=["POST"])
def show_summary():
    """Process email login and display club dashboard.
    - Validates email format
    - Looks up club by email
    - Displays competition list
    - Redirects with error if invalid
    """
    email = request.form.get("email")
    try:
        club = get_club_by_email(email, clubs)
        return render_welcome_page(club)
    except (ValueError, LookupError) as e:
        flash(str(e))
        return redirect(url_for("index"))


@app.route("/book/<competition_id>/<club_id>")
def book(competition_id, club_id):
    """Display booking form for specific competition.
    - Validates club/competition IDs
    - Calculates available places
    - Shows booking interface
    - Handles invalid lookups
    """
    try:
        club = get_club_by_id(club_id, clubs)
        competition = get_competition_by_id(competition_id, competitions)
        return render_booking_page(club, competition)
    except LookupError:
        flash("Something went wrong-please try again")
        return redirect(url_for("index"))


@app.route("/purchase_places", methods=["POST"])
def purchase_places():
    """Process booking submission.
    - Validates booking constraints
    - Updates all related datasets
    - Confirms success or returns errors

    Handles:
    - Invalid dates/points/places
    - Concurrent booking limits
    """
    club = get_club_by_id(request.form.get("club"), clubs)
    competition = get_competition_by_id(request.form.get("competition"), competitions)
    places_required = int(request.form["places"])
    try:
        validate_booking(club, competition, places_required)
        update_and_save_booking(club, competition, clubs, competitions, places_required)
        flash("Great-booking complete!")
        return render_welcome_page(club)
    except BookingValidationError as e:
        flash(str(e))
        return render_booking_page(club, competition, status_code=400)


@app.route("/points_board", methods=["get"])
def show_points_board():
    """Display clubs ranking by points.
    Public view showing all clubs and their current points.
    """
    return render_template("board.html", clubs=load_clubs())


@app.route("/logout")
def logout():
    """Terminate session and return to login page."""
    return redirect(url_for("index"))
