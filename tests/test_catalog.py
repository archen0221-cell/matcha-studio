def test_guest_can_browse_six_curated_recipes(client):
    response = client.get("/recipes")

    assert response.status_code == 200
    assert b"Spiced Maple Matcha Latte" in response.data
    assert b"Gingerbread Matcha Latte" in response.data
    assert b"Classic Matcha" in response.data
    assert response.data.count(b'class="recipe-card"') == 6
    assert response.data.count(b"Seasonal") == 3
    assert response.get_data(as_text=True).count("Classic ·") == 3


def test_guest_can_view_recipe_details(client):
    response = client.get("/recipes/spiced-maple-matcha-latte")

    assert response.status_code == 200
    assert b"Dry matcha powder" in response.data
    assert b"6.00 g" in response.data
    assert b"Ground cinnamon" in response.data
    assert b"8 minutes" in response.data
    assert b"Sift the matcha" in response.data


def test_seeded_matcha_quantities_follow_the_milk_ratio(client):
    milk_recipes = (
        "spiced-maple-matcha-latte",
        "gingerbread-matcha-latte",
        "cranberry-vanilla-matcha",
        "iced-matcha-latte",
        "honey-matcha-latte",
    )
    for slug in milk_recipes:
        response = client.get(f"/recipes/{slug}")
        assert response.status_code == 200
        assert b"Dry matcha powder" in response.data
        assert b"6.00 g" in response.data
        assert b"180.00 mL" in response.data
        assert b"60.00 mL" in response.data

    classic = client.get("/recipes/classic-matcha")
    assert classic.status_code == 200
    assert b"2.00 g" in classic.data
    assert b"70.00 mL" in classic.data


def test_guest_can_search_recipe_titles_and_ingredients(client):
    title_match = client.get("/recipes", query_string={"q": "Gingerbread"})
    assert title_match.status_code == 200
    assert b"Gingerbread Matcha Latte" in title_match.data
    assert b"Classic Matcha" not in title_match.data

    ingredient_match = client.get("/recipes", query_string={"q": "molasses"})
    assert ingredient_match.status_code == 200
    assert b"Gingerbread Matcha Latte" in ingredient_match.data
    assert b"Spiced Maple Matcha Latte" not in ingredient_match.data
