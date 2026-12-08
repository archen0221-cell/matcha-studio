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


def _ingredient_form_data(names, quantities, units, other_units=None):
    if other_units is None:
        other_units = [""] * len(names)
    return {
        "ingredient_name": names,
        "ingredient_quantity": quantities,
        "ingredient_unit": units,
        "ingredient_other_unit": other_units,
    }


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
    assert b'id="add-variation-ingredient"' in detail.data
    assert b'data-remove-ingredient' in detail.data
    assert b'name="ingredient_name"' in detail.data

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


def test_member_can_add_ingredient_without_changing_source_or_other_variations(client):
    _sign_in_member(client, "add-ingredient@example.com", "AddIngredient")
    first_creation = client.post(
        "/recipes/classic-matcha/variations",
        data={"name": "First variation"},
        follow_redirects=False,
    )
    second_creation = client.post(
        "/recipes/classic-matcha/variations",
        data={"name": "Second variation"},
        follow_redirects=False,
    )
    first_path = first_creation.headers["Location"]
    second_path = second_creation.headers["Location"]

    update = client.post(
        f"{first_path}/ingredients",
        data=_ingredient_form_data(
            ["Ceremonial matcha", "Oat milk", "Vanilla syrup"],
            ["2", "75", "1.5"],
            ["g", "mL", "tsp"],
        ),
    )

    assert update.status_code == 302
    first_detail = client.get(first_path)
    second_detail = client.get(second_path)
    source_detail = client.get("/recipes/classic-matcha")
    assert b'value="Ceremonial matcha"' in first_detail.data
    assert b'value="Oat milk"' in first_detail.data
    assert b'value="Vanilla syrup"' in first_detail.data
    assert b"Sift the matcha into a bowl" in first_detail.data
    assert b'value="Dry matcha powder"' in second_detail.data
    assert b'value="Oat milk"' not in second_detail.data
    assert b'value="Vanilla syrup"' not in second_detail.data
    assert b"2.00 g" in source_detail.data
    assert b"70.00 mL" in source_detail.data


def test_member_can_remove_an_ingredient_from_private_variation(client):
    _sign_in_member(client, "remove-ingredient@example.com", "RemoveIngredient")
    creation = client.post(
        "/recipes/classic-matcha/variations",
        data={"name": "Simpler matcha"},
        follow_redirects=False,
    )
    variation_path = creation.headers["Location"]

    update = client.post(
        f"{variation_path}/ingredients",
        data=_ingredient_form_data(
            ["Dry matcha powder"],
            ["2"],
            ["g"],
        ),
    )

    assert update.status_code == 302
    detail = client.get(variation_path)
    assert b'value="Dry matcha powder"' in detail.data
    assert b'value="Hot water"' not in detail.data


def test_member_can_swap_an_ingredient_name_and_unit(client):
    _sign_in_member(client, "swap-ingredient@example.com", "SwapIngredient")
    creation = client.post(
        "/recipes/classic-matcha/variations",
        data={"name": "Oat matcha"},
        follow_redirects=False,
    )
    variation_path = creation.headers["Location"]

    update = client.post(
        f"{variation_path}/ingredients",
        data=_ingredient_form_data(
            ["Ceremonial matcha", "Oat milk"],
            ["2", "60"],
            ["g", "Other"],
            ["", "splash"],
        ),
    )

    assert update.status_code == 302
    detail = client.get(variation_path)
    assert b'value="Ceremonial matcha"' in detail.data
    assert b'value="Oat milk"' in detail.data
    assert b'value="splash"' in detail.data
    assert b'<option value="Other" selected>' in detail.data


def test_empty_or_invalid_ingredient_submission_preserves_variation(client):
    _sign_in_member(client, "invalid-ingredients@example.com", "InvalidIngredients")
    creation = client.post(
        "/recipes/classic-matcha/variations",
        data={"name": "Valid matcha"},
        follow_redirects=False,
    )
    variation_path = creation.headers["Location"]

    empty_update = client.post(f"{variation_path}/ingredients", data={})
    invalid_update = client.post(
        f"{variation_path}/ingredients",
        data=_ingredient_form_data(
            ["Dry matcha powder", "Hot water"],
            ["2", "70"],
            ["g", "cups"],
        ),
    )
    invalid_quantity_update = client.post(
        f"{variation_path}/ingredients",
        data=_ingredient_form_data(
            ["Dry matcha powder", "Hot water"],
            ["2", "70.123"],
            ["g", "mL"],
        ),
    )
    missing_name_update = client.post(
        f"{variation_path}/ingredients",
        data=_ingredient_form_data(
            ["", "Hot water"],
            ["2", "70"],
            ["g", "mL"],
        ),
    )

    assert empty_update.status_code == 400
    assert invalid_update.status_code == 400
    assert invalid_quantity_update.status_code == 400
    assert missing_name_update.status_code == 400
    detail = client.get(variation_path)
    assert b'value="Dry matcha powder"' in detail.data
    assert b'value="Hot water"' in detail.data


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
        data=_ingredient_form_data(
            ["Dry matcha powder", "Hot water"],
            ["2.50", "75"],
            ["g", "mL"],
        ),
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
        data=_ingredient_form_data(
            ["Changed matcha", "Changed water"],
            ["9", "9"],
            ["g", "mL"],
        ),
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
