def get_data(data, name):
    return next(d for d in data if d["name"] == name)


class TestAuthentification:

    def test_valid_email_can_connect(self, mocked_data, client):
        club = get_data(mocked_data["clubs"], "valid_club")

        response = client.post("/show_summary", data={"email": club["email"]})

        assert response.status_code == 200
        assert f"Welcome, {club['email']}" in response.data.decode()

    def test_invalid_email_raise_error(self, client):
        email = "bademail@bad.com"

        response = client.post("/show_summary", data={"email": email})

        assert response.status_code == 302
        assert response.location == "/"
        redirected = client.get(response.location)
        assert b"Sorry, that email wasn&#39;t found" in redirected.data


class TestBookingBackend:

    def test_club_book_valid_amount(self, mocked_data, client):
        club = get_data(mocked_data["clubs"], "15_points_club")
        competition = get_data(mocked_data["competitions"], "25_places_competition")

        response = client.post(
            "/purchase_places",
            data={
                "club": club["name"],
                "competition": competition["name"],
                "places": "5",
            },
        )

        assert response.status_code == 200
        assert competition["number_of_places"] == 20
        assert b"Great-booking complete!" in response.data

    def test_club_book_more_than_their_points(self, mocked_data, client):
        club = get_data(mocked_data["clubs"], "2_points_club")
        competition = get_data(mocked_data["competitions"], "25_places_competition")

        response = client.post(
            "/purchase_places",
            data={
                "club": club["name"],
                "competition": competition["name"],
                "places": "14",
            },
        )

        assert response.status_code == 403
        assert b"Not enough points" in response.data

    def test_club_book_more_than_competition_places(self, mocked_data, client):
        club = get_data(mocked_data["clubs"], "15_points_club")
        competition = get_data(mocked_data["competitions"], "5_places_competition")

        response = client.post(
            "/purchase_places",
            data={
                "club": club["name"],
                "competition": competition["name"],
                "places": "10",
            },
        )

        assert response.status_code == 403
        assert b"There aren't that many places available"

    def test_booking_updates_club_points(self, mocked_data, client):
        club = get_data(mocked_data["clubs"], "15_points_club")
        competition = get_data(mocked_data["competitions"], "25_places_competition")

        response = client.post(
            "/purchase_places",
            data={
                "club": club["name"],
                "competition": competition["name"],
                "places": "10",
            },
        )

        assert response.status_code == 200
        assert club["points"] == 5

    def test_club_cannot_book_past_competition(self, mocked_data, client):
        club = get_data(mocked_data["clubs"], "15_points_club")
        competition = get_data(mocked_data["competitions"], "past_competition")

        response = client.post(
            "/purchase_places",
            data={
                "club": club["name"],
                "competition": competition["name"],
                "places": "5",
            },
        )

        assert response.status_code == 403
        assert b"That competition is over" in response.data


class TestBookingFrontend:

    def test_club_cannot_book_more_than_points(self, mocked_data, client):
        club = get_data(mocked_data["clubs"], "15_points_club")
        competition = get_data(mocked_data["competitions"], "25_places_competition")

        response = client.get(f"/book/{competition["name"]}/{club["name"]}")

        assert f'max="{club["points"]}"' in response.data.decode()

    def test_club_cannot_book_more_than_places(self, mocked_data, client):
        club = get_data(mocked_data["clubs"], "15_points_club")
        competition = get_data(mocked_data["competitions"], "5_places_competition")

        response = client.get(f"/book/{competition['name']}/{club['name']}")

        assert f'max="{competition["number_of_places"]}"' in response.data.decode()

    def test_club_cannot_book_when_no_places(self, mocked_data, client):
        club = get_data(mocked_data["clubs"], "15_points_club")
        competition = get_data(mocked_data["competitions"], "no_places_competition")

        response = client.post("/show_summary", data={"email": club["email"]})

        assert (
            f"/book/{competition['name']}/{club['name']}" not in response.data.decode()
        )

    def test_club_cannot_book_past_competition(self, mocked_data, client):
        club = get_data(mocked_data["clubs"], "15_points_club")
        competition = get_data(mocked_data["competitions"], "past_competition")

        response = client.post("/show_summary", data={"email": club["email"]})

        assert (
            f"/book/{competition['name']}/{club['name']}" not in response.data.decode()
        )
