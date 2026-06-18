from tests.helpers import get_data, login


def test_login(browser, mock_data):
    club = get_data(mock_data["clubs"], "valid_club")
    login(browser, club["email"])
    assert f"Welcome, {club['email']}" in browser.page_source
