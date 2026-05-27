class TestAuthentification:

    def test_valid_email_can_connect(self, client):
        email = "john@simplylift.co"
        response = client.post("/showSummary", data={"email": email})

        assert response.status_code == 200
        assert f"Welcome, {email}" in response.data.decode()

    def test_invalid_email_raise_error(self, client):
        email = "bademail@bad.com"
        response = client.post("/showSummary", data={"email": email})

        assert response.status_code == 302
        assert response.location == "/"

        redirected = client.get(response.location)
        assert b"Sorry, that email wasn&#39;t found" in redirected.data


class TestBooking:

    def test_club_book_correct_ammount(
        self, mocker, client, test_clubs, test_competitions
    ):
        mocker.patch("server.clubs", test_clubs)
        mocker.patch("server.competitions", test_competitions)
        response = client.post(
            "/purchasePlaces",
            data={
                "club": test_clubs[0]["name"],
                "competition": test_competitions[0]["name"],
                "places": "5",
            },
        )
        assert response.status_code == 200
        assert test_competitions[0]["numberOfPlaces"] == 20
        assert b"Great-booking complete!" in response.data

    def test_club_book_more_than_their_point(
        self, mocker, client, test_clubs, test_competitions
    ):
        mocker.patch("server.clubs", test_clubs)
        mocker.patch("server.competitions", test_competitions)
        response = client.post(
            "/purchasePlaces",
            data={
                "club": test_clubs[0]["name"],
                "competition": test_competitions[0]["name"],
                "places": "14",
            },
        )
        assert response.status_code == 403
        assert b"Not enough points" in response.data

    def test_front_allow_booking_compared_to_club_points(
        self, client, test_clubs, test_competitions
    ):
        response = client.get(
            f"/book/{test_competitions[0]["name"]}/{test_clubs[0]["name"]}"
        )
        assert f'max="{test_clubs[0]["points"]}"' in response.data.decode()
