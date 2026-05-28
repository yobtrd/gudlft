class TestAuthentification:

    def test_valid_email_can_connect(self, mocked_data, client):
        email = mocked_data["clubs"][0]["email"]
        response = client.post("/show_summary", data={"email": email})

        assert response.status_code == 200
        assert f"Welcome, {email}" in response.data.decode()

    def test_invalid_email_raise_error(self, client):
        email = "bademail@bad.com"
        response = client.post("/show_summary", data={"email": email})

        assert response.status_code == 302
        assert response.location == "/"

        redirected = client.get(response.location)
        assert b"Sorry, that email wasn&#39;t found" in redirected.data


class TestBookingBackend:

    def test_club_book_correct_ammount_on_valid_date(self, mocked_data, client):
        club = mocked_data["clubs"][0]
        competition = mocked_data["competitions"][0]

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

    def test_club_book_more_than_their_point(self, mocked_data, client):
        club = mocked_data["clubs"][0]
        competition = mocked_data["competitions"][0]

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
        club = mocked_data["clubs"][0]
        competition = mocked_data["competitions"][1]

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
        club = mocked_data["clubs"][0]
        competition = mocked_data["competitions"][0]

        response = client.post(
            "/purchase_places",
            data={
                "club": club["name"],
                "competition": competition["name"],
                "places": "10",
            },
        )

        assert response.status_code == 200
        assert club["points"] == 3

    def test_club_book_correct_ammount_on_past_date(self, mocked_data, client):
        club = mocked_data["clubs"][0]
        competition = mocked_data["competitions"][2]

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

    def test_front_allow_booking_compared_to_club_points(self, mocked_data, client):
        club = mocked_data["clubs"][0]
        competition = mocked_data["competitions"][0]

        response = client.get(f"/book/{competition["name"]}/{club["name"]}")

        assert f'max="{club["points"]}"' in response.data.decode()

    def test_front_allow_booking_compared_to_competition_places(
        self, mocked_data, client
    ):
        club = mocked_data["clubs"][0]
        competition = mocked_data["competitions"][1]

        response = client.get(f"/book/{competition['name']}/{club['name']}")

        assert f'max="{competition["number_of_places"]}"' in response.data.decode()

    def test_front_disable_booking_when_no_places_in_competition(
        self, mocked_data, client
    ):

        club = mocked_data["clubs"][0]
        competition = mocked_data["competitions"][3]

        response = client.post("/show_summary", data={"email": club["email"]})

        assert (
            f"/book/{competition['name']}/{club['name']}" not in response.data.decode()
        )

    def test_front_disable_booking_for_past_competition(self, mocked_data, client):

        club = mocked_data["clubs"][0]
        competition = mocked_data["competitions"][2]

        response = client.post("/show_summary", data={"email": club["email"]})

        assert (
            f"/book/{competition['name']}/{club['name']}" not in response.data.decode()
        )
