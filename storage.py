import json
import os


def get_path(filename):
    """Return appropriate file path based on APP_ENV.
    Uses test data directory for "locust" environment.
    """
    if os.getenv("APP_ENV") == "locust":
        return os.path.join("tests", "performance_tests", "data", filename)
    return filename


def load_json(path):
    """Load JSON file content or return empty dict if invalid."""
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.decoder.JSONDecodeError):
        return {}


def save_json(path, key, data):
    """Save data under given key to JSON file.
    Creates parent directories if needed.
    """
    path = get_path(path)

    dir_name = os.path.dirname(path)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)

    with open(path, "w") as f:
        json.dump({key: data}, f, indent=4)


def load_clubs(path="clubs.json"):
    """Load and validate clubs from JSON file.
    Converts points to integers automatically.
    """
    data = load_json(path)
    clubs = data.get("clubs", [])
    for c in clubs:
        c["points"] = int(c["points"])
    return clubs


def load_competitions(path="competitions.json"):
    """Load and validate competitions from JSON file.
    Converts places to integers automatically.
    """
    data = load_json(path)
    competitions = data.get("competitions", [])
    for c in competitions:
        c["places"] = int(c["places"])
    return competitions


def load_bookings(path="bookings.json"):
    """Load and validate bookings from JSON file.
    Converts places_booked to integers automatically.
    """
    data = load_json(path)
    bookings = data.get("bookings", [])
    for b in bookings:
        b["places_booked"] = int(b["places_booked"])
    return bookings


def save_clubs(clubs, path="clubs.json"):
    """Persist clubs data to JSON file.
    Converts points to strings before saving.
    """
    clubs_to_save = [{**c, "points": str(c["points"])} for c in clubs]
    save_json(path, "clubs", clubs_to_save)


def save_competitions(competitions, path="competitions.json"):
    """Persist competitions data to JSON file.
    Converts places to strings before saving.
    """
    comps_to_save = [{**c, "places": str(c["places"])} for c in competitions]
    save_json(path, "competitions", comps_to_save)


def save_bookings(bookings, path="bookings.json"):
    """Persist bookings data to JSON file.
    Converts places_booked to strings before saving.
    """
    bookings_to_save = [
        {**b, "places_booked": str(b["places_booked"])} for b in bookings
    ]
    save_json(path, "bookings", bookings_to_save)


def get_club_by_email(email, clubs):
    """Persist bookings data to JSON file.
    Converts places_booked to strings before saving.
    """
    if not email:
        raise ValueError("Email cannot be empty")
    club = next((c for c in clubs if c["email"] == email), None)
    if not club:
        raise LookupError("Sorry, that email wasn't found")
    return club


def get_competition_by_id(id, competitions):
    """Find competition by ID.
    Raises:
        LookupError: If competition not found
    """
    competition = next((c for c in competitions if c["id"] == id), None)
    if competition is None:
        raise LookupError("Competition not found")
    return competition


def get_club_by_id(id, clubs):
    """Find club by ID.
    Raises:
        LookupError: If club not found
    """
    club = next((c for c in clubs if c["id"] == id), None)
    if club is None:
        raise LookupError("Club not found")
    return club
