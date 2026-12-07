def test_guest_can_open_matcha_studio_homepage(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Matcha Studio" in response.data
