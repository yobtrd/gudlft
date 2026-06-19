from selenium.webdriver.common.by import By

from storage import load_clubs, load_competitions


def get_data(data, id):
    """Fetch mock data by ID across test files."""
    return next(d for d in data if d["id"] == id)


def login(browser, email):
    """Log in a user using a club email."""
    browser.find_element(By.NAME, "email").send_keys(email)
    browser.find_element(By.TAG_NAME, "button").click()


def load_tmp_data(tmp_path):
    """Load test data from temporary JSON files.
    Returns dict with "clubs" and "competitions" keys.
    """
    return {
        "clubs": load_clubs(tmp_path / "clubs.json"),
        "competitions": load_competitions(tmp_path / "competitions.json"),
    }
