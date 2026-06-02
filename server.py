import json
from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "something_special"


class BookingValidationError(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(message)


def load_clubs():
    with open("clubs.json") as c:
        list_of_clubs = json.load(c)["clubs"]
        return list_of_clubs


def load_competitions():
    with open("competitions.json") as comps:
        list_of_competitions = json.load(comps)["competitions"]
        return list_of_competitions


def load_bookings():
    try:
        with open("bookings.json") as f:
            return json.load(f)["bookings"]
    except FileNotFoundError, json.JSONDecodeError:
        return []


def save_clubs(clubs_list, path="clubs.json"):
    with open(path, "w") as f:
        json.dump({"clubs": clubs_list}, f, indent=4)


def save_competitions(competitions_list, path="competitions.json"):
    with open(path, "w") as f:
        json.dump({"competitions": competitions_list}, f, indent=4)


def save_bookings(bookings_list, path="bookings.json"):
    with open(path, "w") as f:
        json.dump({"bookings": bookings_list}, f, indent=4)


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


def validate_booking(
    club, competition, club_points, competition_places, places_required
):
    already_booked = get_already_booked(club, competition)
    competition_date = parse_date(competition["date"])

    if competition_date < datetime.now():
        raise BookingValidationError("That competition is over")
    elif places_required > club_points:
        raise BookingValidationError("Not enough points")
    elif places_required > competition_places:
        raise BookingValidationError("There aren't that many places available")
    elif places_required + already_booked > 12:
        raise BookingValidationError(
            "You cannot book more than 12 places per competition"
        )


def get_already_booked(club, competition):
    bookings = load_bookings()
    return sum(
        int(b["places_booked"])
        for b in bookings
        if b["club"] == club["name"] and b["competition"] == competition["name"]
    )


def calculate_max_booking(club, competition, already_booked):
    club_points = int(club["points"])
    competition_places = int(competition["number_of_places"])
    return min(club_points, competition_places, 12 - already_booked)


def enrich_competition(competition):
    return {
        **competition,
        "has_places": int(competition["number_of_places"]) > 0,
        "is_current": parse_date(competition["date"]) > datetime.now(),
    }


def parse_date(date):
    return datetime.strptime(date, "%Y-%m-%d %H:%M:%S")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/show_summary", methods=["POST"])
def show_summary():
    try:
        club = [club for club in clubs if club["email"] == request.form["email"]][0]
        return render_welcome_page(club)
    except IndexError:
        flash("Sorry, that email wasn't found")
        return redirect(url_for("index"))


@app.route("/book/<competition>/<club>")
def book(competition, club):
    found_club = [c for c in clubs if c["name"] == club][0]
    found_competition = [c for c in competitions if c["name"] == competition][0]

    if found_club and found_competition:
        return render_booking_page(found_club, found_competition)
    else:
        flash("Something went wrong-please try again")
        return render_welcome_page(club)


@app.route("/purchase_places", methods=["POST"])
def purchase_places():
    competition = [c for c in competitions if c["name"] == request.form["competition"]][
        0
    ]
    club = [c for c in clubs if c["name"] == request.form["club"]][0]
    places_required = int(request.form["places"])

    try:
        validate_booking(
            club,
            competition,
            int(club["points"]),
            int(competition["number_of_places"]),
            places_required,
        )
        update_and_save_booking(club, competition, places_required)
        flash("Great-booking complete!")
        return render_welcome_page(club)

    except BookingValidationError as e:
        flash(e.message)
        return render_booking_page(club, competition, status_code=403)


def update_and_save_booking(club, competition, places_required):
    club["points"] = int(club["points"]) - places_required
    competition["number_of_places"] = (
        int(competition["number_of_places"]) - places_required
    )
    bookings = update_or_create_booking(
        club["name"], competition["name"], places_required
    )

    save_clubs(clubs)
    save_competitions(competitions)
    save_bookings(bookings)


def update_or_create_booking(club_name, competition_name, new_places):
    bookings = load_bookings()

    for booking in bookings:
        if booking["club"] == club_name and booking["competition"] == competition_name:
            booking["places_booked"] += new_places
            return bookings

    bookings.append(
        {
            "club": club_name,
            "competition": competition_name,
            "places_booked": new_places,
        }
    )
    return bookings


# TODO: Add route for points display


@app.route("/logout")
def logout():
    return redirect(url_for("index"))
