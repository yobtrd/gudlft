def test_valid_email_can_connect(client):
    email = "john@simplylift.co"
    response = client.post("/showSummary", data={"email": email})

    assert response.status_code == 200
    assert f"Welcome, {email}" in response.data.decode()


def test_invalid_email_raise_error(client, caplog):
    email = "bademail@bad.com"
    response = client.post("/showSummary", data={"email": email})

    assert response.status_code == 302
    assert response.location == "/"

    redirected = client.get(response.location)
    assert b"Sorry, that email wasn&#39;t found" in redirected.data
