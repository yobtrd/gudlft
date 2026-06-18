from tests.helpers import get_data


# GET /index
# ===================
def test_index_returns_200(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Welcome" in response.data


# POST /show_summary
# ====================
def test_valid_email_can_connect(mock_data, client):
    valid_club = get_data(mock_data["clubs"], "valid_club")

    response = client.post("/show_summary", data={"email": valid_club["email"]})

    assert response.status_code == 200
    assert f"Welcome, {valid_club['email']}" in response.data.decode()


def test_invalid_email_raise_error(client):
    email = "bademail@bad.com"

    response = client.post("/show_summary", data={"email": email})

    assert response.status_code == 302
    assert response.location == "/"
    redirected = client.get(response.location)
    assert b"Sorry, that email wasn&#39;t found" in redirected.data


# GET /logout
# ===================
def test_logout_redirects_to_home(client):
    response = client.get("/logout")

    assert response.status_code == 302
    assert response.location == "/"
