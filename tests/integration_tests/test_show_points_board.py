def test_points_board_integration(mocker, test_clubs, client):
    mocker.patch("server.load_clubs", return_value=test_clubs)

    response = client.get("/points_board")

    assert response.status_code == 200
    assert b"valid_club" in response.data
    assert b"10" in response.data
