from selenium.webdriver.common.by import By

from tests.helpers import get_data, load_tmp_data, login


def test_persitence_saving_booking(live_server, browser, persistence_data, tmp_path):
    club = get_data(persistence_data["clubs"], "15_points_club")
    competition = get_data(persistence_data["competitions"], "25_places_competition")

    login(browser, club["email"])

    browser.get(f"{live_server}/book/{competition['id']}/{club['id']}")
    browser.find_element(By.NAME, "places").send_keys(10)
    browser.find_element(By.TAG_NAME, "button").click()

    updated_data = load_tmp_data(tmp_path)
    target_club = next(c for c in updated_data["clubs"] if c["id"] == "15_points_club")
    target_competition = next(
        c for c in updated_data["competitions"] if c["id"] == "25_places_competition"
    )
    assert target_club["points"] == 5
    assert target_competition["places"] == 15


def test_persitence_multiple_booking(live_server, browser, persistence_data):
    club = get_data(persistence_data["clubs"], "15_points_club")
    competition = get_data(persistence_data["competitions"], "25_places_competition")

    login(browser, club["email"])

    browser.get(f"{live_server}/book/{competition['id']}/{club['id']}")
    browser.find_element(By.NAME, "places").send_keys(10)
    browser.find_element(By.TAG_NAME, "button").click()

    browser.get(f"{live_server}/logout")

    login(browser, club["email"])

    browser.get(f"{live_server}/book/{competition['id']}/{club['id']}")
    assert "Places available: 15" in browser.page_source
    assert "Points available: 5" in browser.page_source
    assert "Places already booked for this competition: 10" in browser.page_source
