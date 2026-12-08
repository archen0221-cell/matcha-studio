def _sign_in_member(client, email, display_name):
    registration = client.post(
        "/register",
        data={
            "email": email,
            "display_name": display_name,
            "password": "StrongPass!123",
        },
    )
    verification_url = registration.get_json()["verification_url"]
    client.get(verification_url)
    return client.post(
        "/login",
        data={"email": email, "password": "StrongPass!123"},
    )


def _login_member(client, email):
    return client.post(
        "/login",
        data={"email": email, "password": "StrongPass!123"},
    )


def test_guest_is_prompted_to_sign_in_when_favoriting_recipe(client):
    response = client.post(
        "/recipes/classic-matcha/favorite",
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Please sign in to add recipes to Favorites." in response.data


def test_guest_cannot_view_favorites(client):
    response = client.get("/favorites", follow_redirects=True)

    assert response.status_code == 200
    assert b"Please sign in to view your Favorites." in response.data


def test_member_can_add_and_remove_a_recipe_from_favorites(client):
    login = _sign_in_member(client, "favorites@example.com", "FavoritesMember")
    assert login.status_code == 302

    empty_page = client.get("/favorites")
    assert empty_page.status_code == 200
    assert b"No recipes saved yet" in empty_page.data

    add = client.post("/recipes/classic-matcha/favorite")
    assert add.status_code == 302
    assert b"Remove from Favorites" in client.get(
        "/recipes/classic-matcha"
    ).data
    assert b"Classic Matcha" in client.get("/favorites").data

    remove = client.post("/recipes/classic-matcha/unfavorite")
    assert remove.status_code == 302
    assert b"No recipes saved yet" in client.get("/favorites").data


def test_repeated_favorite_add_does_not_duplicate_recipe(client):
    _sign_in_member(client, "duplicate@example.com", "DuplicateMember")

    client.post("/recipes/classic-matcha/favorite")
    client.post("/recipes/classic-matcha/favorite")

    favorites_page = client.get("/favorites")
    assert favorites_page.status_code == 200
    assert favorites_page.data.count(b'class="recipe-card"') == 1


def test_member_cannot_view_another_members_favorites(client):
    _sign_in_member(client, "owner@example.com", "FavoriteOwner")
    client.post("/recipes/classic-matcha/favorite")
    client.post("/logout")

    _sign_in_member(client, "visitor@example.com", "FavoriteVisitor")
    visitor_page = client.get("/favorites")
    assert visitor_page.status_code == 200
    assert b"Classic Matcha" not in visitor_page.data
    assert b"No recipes saved yet" in visitor_page.data
    client.post("/recipes/classic-matcha/unfavorite")

    client.post("/logout")
    _login_member(client, "owner@example.com")
    owner_page = client.get("/favorites")
    assert b"Classic Matcha" in owner_page.data
