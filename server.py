import json
from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, url_for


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
            return json.load(f)
    except FileNotFoundError, json.JSONDecodeError:
        return []


app = Flask(__name__)
app.secret_key = "something_special"

competitions = load_competitions()
clubs = load_clubs()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/show_summary", methods=["POST"])
def show_summary():
    try:
        club = [club for club in clubs if club["email"] == request.form["email"]][0]
        enriched_competitions = [
            {
                **c,
                "has_places": int(c["number_of_places"]) > 0,
                "is_current": datetime.strptime(c["date"], "%Y-%m-%d %H:%M:%S")
                > datetime.now(),
            }
            for c in competitions
        ]
        return render_template(
            "welcome.html", club=club, competitions=enriched_competitions
        )
    except IndexError:
        flash("Sorry, that email wasn't found")
        return redirect(url_for("index"))


@app.route("/book/<competition>/<club>")
def book(competition, club):
    found_club = [c for c in clubs if c["name"] == club][0]
    found_competition = [c for c in competitions if c["name"] == competition][0]

    if found_club and found_competition:
        return render_template(
            "booking.html", club=found_club, competition=found_competition
        )
    else:
        flash("Something went wrong-please try again")
        return render_template("welcome.html", club=club, competitions=competitions)


@app.route("/purchase_places", methods=["POST"])
def purchase_places():
    competition = [c for c in competitions if c["name"] == request.form["competition"]][
        0
    ]
    club = [c for c in clubs if c["name"] == request.form["club"]][0]

    places_required = int(request.form["places"])
    club_points = int(club["points"])
    competition_places = int(competition["number_of_places"])
    competition_date = datetime.strptime(competition["date"], "%Y-%m-%d %H:%M:%S")
    already_booked = get_already_booked(club, competition)

    if places_required > club_points:
        flash("Not enough points")
        return render_template("booking.html", club=club, competition=competition), 403
    elif places_required > competition_places:
        flash("There aren't that many places available")
        return render_template("booking.html", club=club, competition=competition), 403
    elif competition_date < datetime.now():
        flash("That competition is over")
        return render_template("booking.html", club=club, competition=competition), 403
    elif places_required + already_booked > 12:
        flash("You cannot book more than 12 places per competition")
        return render_template("booking.html", club=club, competition=competition), 403
    else:
        competition["number_of_places"] = competition_places - places_required
        club["points"] = club_points - places_required
        flash("Great-booking complete!")
        return render_template("welcome.html", club=club, competitions=competitions)


def get_already_booked(club, competition):
    bookings = load_bookings()
    return sum(
        int(b["places_booked"])
        for b in bookings
        if b["club"] == club["name"] and b["competition"] == competition["name"]
    )


# TODO: Add route for points display


@app.route("/logout")
def logout():
    return redirect(url_for("index"))
