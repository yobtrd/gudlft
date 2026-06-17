from bs4 import BeautifulSoup


def test_points_board_integration(mocker, test_clubs, client):
    mocker.patch("server.load_clubs", return_value=test_clubs)

    response = client.get("/points_board")

    soup = BeautifulSoup(response.data, "html.parser")

    rows = soup.find_all("tr")

    assert response.status_code == 200
    assert any("Valid Club" in row.text and "10" in row.text for row in rows)
