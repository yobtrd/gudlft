def get_data(data, name):
    return next(d for d in data if d["name"] == name)


# GET /show_summary
# ===============================
def test_club_cannot_book_when_no_places(mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "no_places_competition")

    response = client.post("/show_summary", data={"email": club["email"]})

    assert f"/book/{competition['name']}/{club['name']}" not in response.data.decode()


def test_club_cannot_book_past_competition_on_summary(mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "past_competition")

    response = client.post("/show_summary", data={"email": club["email"]})

    assert f"/book/{competition['name']}/{club['name']}" not in response.data.decode()


def test_club_cannot_book_when_no_points(mock_data, client):
    club = get_data(mock_data["clubs"], "no_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

    response = client.post("/show_summary", data={"email": club["email"]})

    assert f"/book/{competition['name']}/{club['name']}" not in response.data.decode()


# GET /book/<competition>/<club>
# ================================
def test_club_cannot_book_more_than_points(mock_data, client):
    club = get_data(mock_data["clubs"], "2_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

    response = client.get(f"/book/{competition['name']}/{club['name']}")

    assert f'max="{club["points"]}"' in response.data.decode()


def test_club_cannot_book_more_than_places(mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "5_places_competition")

    response = client.get(f"/book/{competition['name']}/{club['name']}")

    assert f'max="{competition["places"]}"' in response.data.decode()


def test_club_cannot_book_more_than_12_places(mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

    response = client.get(f"/book/{competition['name']}/{club['name']}")

    assert 'max="12"' in response.data.decode()


def test_cannot_book_more_than_12_minus_already_booked(mocker, mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")
    mocker.patch(
        "server.load_bookings",
        return_value=[
            {
                "competition": "25_places_competition",
                "club": "15_points_club",
                "places_booked": 10,
            }
        ],
    )
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

    response = client.get(f"/book/{competition['name']}/{club['name']}")

    assert 'max="2"' in response.data.decode()


def test_booking_template_display_already_booked_if_exist(mocker, mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")
    mocker.patch(
        "server.load_bookings",
        return_value=[
            {
                "competition": "25_places_competition",
                "club": "15_points_club",
                "places_booked": 10,
            }
        ],
    )

    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

    response = client.get(f"/book/{competition['name']}/{club['name']}")

    assert "Places already booked for this competition: 10" in response.data.decode()


def test_booking_template_dont_display_already_booked_if_none(
    mocker, mock_data, client
):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")
    mocker.patch(
        "server.load_bookings",
        return_value=[],
    )

    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

    response = client.get(f"/book/{competition['name']}/{club['name']}")

    assert "Places already booked for this competition:" not in response.data.decode()


# POST /purchase_places
# ==================================
def test_club_book_valid_amount(mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

    response = client.post(
        "/purchase_places",
        data={
            "club": club["name"],
            "competition": competition["name"],
            "places": "5",
        },
    )

    assert response.status_code == 200
    assert competition["places"] == 20
    assert b"Great-booking complete!" in response.data


def test_club_cannot_book_more_than_their_points(mock_data, client):
    club = get_data(mock_data["clubs"], "2_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

    response = client.post(
        "/purchase_places",
        data={
            "club": club["name"],
            "competition": competition["name"],
            "places": "5",
        },
    )

    assert response.status_code == 400
    assert b"Not enough points" in response.data


def test_club_book_more_than_competition_places(mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "5_places_competition")

    response = client.post(
        "/purchase_places",
        data={
            "club": club["name"],
            "competition": competition["name"],
            "places": "10",
        },
    )

    assert response.status_code == 400
    assert b"There aren't that many places available"


def test_club_book_more_than_12_places_at_once(mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

    response = client.post(
        "/purchase_places",
        data={
            "club": club["name"],
            "competition": competition["name"],
            "places": "13",
        },
    )

    assert response.status_code == 400
    assert b"You cannot book more than 12 places per competition"


def test_club_book_more_than_12_places_in_installments(mocker, mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")
    mocker.patch(
        "services.load_bookings",
        return_value=[
            {
                "competition": "25_places_competition",
                "club": "15_points_club",
                "places_booked": 10,
            }
        ],
    )

    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

    response = client.post(
        "/purchase_places",
        data={
            "club": club["name"],
            "competition": competition["name"],
            "places": "3",
        },
    )

    assert response.status_code == 400
    assert b"You cannot book more than 12 places per competition"


def test_booking_updates_club_points(mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "25_places_competition")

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


def test_club_cannot_book_past_competition_on_post(mock_data, client):
    club = get_data(mock_data["clubs"], "15_points_club")
    competition = get_data(mock_data["competitions"], "past_competition")

    response = client.post(
        "/purchase_places",
        data={
            "club": club["name"],
            "competition": competition["name"],
            "places": "5",
        },
    )

    assert response.status_code == 400
    assert b"That competition is over" in response.data
