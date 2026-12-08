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


def test_guest_is_prompted_to_sign_in_to_create_or_view_variations(client):
    create_response = client.post(
        "/recipes/classic-matcha/variations",
        data={"name": "My Matcha"},
        follow_redirects=True,
    )
    assert create_response.status_code == 200
    assert b"Please sign in to create private variations." in create_response.data

    view_response = client.get("/variations", follow_redirects=True)
    assert view_response.status_code == 200
    assert b"Please sign in to view your private variations." in view_response.data


def test_member_can_create_and_revisit_a_named_private_variation(client):
    _sign_in_member(client, "variation@example.com", "VariationMember")

    creation = client.post(
        "/recipes/classic-matcha/variations",
        data={"name": "Morning bowl"},
        follow_redirects=False,
    )
    assert creation.status_code == 302

    detail = client.get(creation.headers["Location"])
    assert detail.status_code == 200
    assert b"Morning bowl" in detail.data
    assert b"Classic Matcha" in detail.data
    assert b"Sift the matcha into a bowl" in detail.data
    assert b'value="2.00"' in detail.data

    listing = client.get("/variations")
    assert b"Morning bowl" in listing.data
    assert b"Classic Matcha" in listing.data


def test_member_can_create_an_unnamed_private_variation(client):
    _sign_in_member(client, "unnamed-variation@example.com", "UnnamedVariation")

    creation = client.post(
        "/recipes/classic-matcha/variations",
        data={},
        follow_redirects=False,
    )

    assert creation.status_code == 302
    detail = client.get(creation.headers["Location"])
    assert b"<title>Untitled variation" in detail.data
    assert b"<h1>Untitled variation</h1>" in detail.data
    assert b"Based on" in detail.data
    assert b"Classic Matcha" in detail.data

    listing = client.get("/variations")
    assert b"Untitled variation" in listing.data
    assert b"Classic Matcha" in listing.data


def test_member_can_edit_variation_quantities_without_changing_source(client):
    _sign_in_member(client, "quantity@example.com", "QuantityMember")
    creation = client.post(
        "/recipes/classic-matcha/variations",
        data={"name": "Larger bowl"},
        follow_redirects=False,
    )
    variation_path = creation.headers["Location"]

    update = client.post(
        f"{variation_path}/ingredients",
        data={"quantity": ["2.50", "75"]},
    )
    assert update.status_code == 302

    variation_detail = client.get(variation_path)
    assert b'value="2.50"' in variation_detail.data
    assert b'value="75.00"' in variation_detail.data

    source_detail = client.get("/recipes/classic-matcha")
    assert b"2.00 g" in source_detail.data
    assert b"70.00 mL" in source_detail.data


def test_member_cannot_view_or_edit_another_members_variation(client):
    _sign_in_member(client, "variation-owner@example.com", "VariationOwner")
    creation = client.post(
        "/recipes/classic-matcha/variations",
        data={"name": "Owner private recipe"},
        follow_redirects=False,
    )
    variation_path = creation.headers["Location"]

    client.post("/logout")
    _sign_in_member(client, "variation-visitor@example.com", "VariationVisitor")

    assert client.get("/variations").data.count(
        b"Owner private recipe"
    ) == 0
    assert client.get(variation_path).status_code == 404
    assert client.post(
        f"{variation_path}/ingredients",
        data={"quantity": ["9", "9"]},
    ).status_code == 404

    client.post("/logout")
    client.post(
        "/login",
        data={
            "email": "variation-owner@example.com",
            "password": "StrongPass!123",
        },
    )
    owner_detail = client.get(variation_path)
    assert b"Owner private recipe" in owner_detail.data
    assert b'value="2.00"' in owner_detail.data
