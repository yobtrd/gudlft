from selenium.webdriver.common.by import By

from tests.helpers import get_data, login


def test_booking(live_server, browser, mock_data):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")
    initial_points = club["points"]
    initial_places = competition["places"]

    login(browser, club["email"])

    browser.get(f"{live_server}/book/{competition['id']}/{club['id']}")
    assert browser.current_url.endswith(f"/book/{competition['id']}/{club['id']}")
    print(browser.page_source)
    assert f"Places available: {initial_places}" in browser.page_source
    assert f"Points available: {initial_points}" in browser.page_source

    browser.find_element(By.NAME, "places").send_keys(10)
    browser.find_element(By.TAG_NAME, "button").click()
    assert browser.current_url.endswith("/purchase_places")
    assert "Great-booking complete!" in browser.page_source
    assert "Points available: 5" in browser.page_source
    assert "Number of Places: 15" in browser.page_source
