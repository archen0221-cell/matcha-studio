import re

from matcha_studio import db
from matcha_studio.catalog import CuratedRecipe, RecipeIngredient


def test_curated_recipe_shows_mass_and_water_gram_values_without_mutating_source(
    client,
):
    response = client.get("/recipes/classic-matcha")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Original measurements" in page
    assert "Grams" in page
    assert "2.0 g" in page
    assert "70.0 g" in page
    assert "70.00 mL" in page

    with client.application.app_context():
        recipe = db.session.scalar(
            db.select(CuratedRecipe).where(CuratedRecipe.slug == "classic-matcha")
        )
        water = db.session.scalar(
            db.select(RecipeIngredient).where(
                RecipeIngredient.recipe_id == recipe.id,
                RecipeIngredient.name == "Hot water",
            )
        )
        assert str(water.quantity) == "70.00"
        assert water.unit == "mL"


def test_unrecognized_curated_volume_keeps_its_original_measurement(client):
    response = client.get("/recipes/cranberry-vanilla-matcha")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert re.search(
        r'class="measurement-grams" hidden>\s*180\.00 mL',
        page,
    )


def _sign_in_member(client, email, display_name):
    registration = client.post(
        "/register",
        data={
            "email": email,
            "display_name": display_name,
            "password": "StrongPass!123",
        },
    )
    client.get(registration.get_json()["verification_url"])
    return client.post(
        "/login",
        data={"email": email, "password": "StrongPass!123"},
    )


def test_community_conversions_use_only_known_factors_and_preserve_source(client):
    _sign_in_member(client, "conversion-author@example.com", "ConversionAuthor")
    created = client.post(
        "/community-recipes/new",
        data={
            "title": "Community Conversion Test",
            "description": "",
            "prep_time_minutes": "5",
            "servings": "1",
            "instructions": "Whisk and serve.",
            "tag_slugs": ["classic"],
            "ingredient_name": [
                "Water",
                "Hot water",
                "Garden blend",
                "Mystery tea",
                "Matcha",
                "Flour",
                "Hot water",
                "Hot water",
                "Brown sugar",
                "Scoop powder",
                "Trace matcha",
            ],
            "ingredient_quantity": [
                "50",
                "2",
                "120",
                "100",
                "1",
                "0.25",
                "1",
                "0.5",
                "1",
                "2",
                "0.05",
            ],
            "ingredient_unit": [
                "mL",
                "tsp",
                "mL",
                "mL",
                "oz",
                "kg",
                "tbsp",
                "US cup",
                "lb",
                "Other",
                "g",
            ],
            "ingredient_other_unit": [
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "scoops",
                "",
            ],
        },
    )
    assert created.status_code == 302
    submissions = client.get("/community-recipes/mine")
    recipe_id = re.search(
        rb'href="/community-recipes/(\d+)/edit"', submissions.data
    ).group(1).decode()
    client.post(f"/community-recipes/{recipe_id}/submit")
    client.post("/logout")

    _sign_in_member(client, "conversion-admin@example.com", "ConversionAdmin")
    bootstrap = client.application.test_cli_runner().invoke(
        args=["admin", "bootstrap", "conversion-admin@example.com"]
    )
    assert bootstrap.exit_code == 0, bootstrap.output
    configured = client.post(
        "/admin/conversions",
        data={
            "canonical_name": "Oat milk",
            "alias": "Garden blend",
            "unit": "mL",
            "grams_per_unit": "0.85",
        },
    )
    assert configured.status_code == 302
    approved = client.post(
        f"/admin/community-recipes/{recipe_id}/approve",
        data={"tag_slugs": ["classic"]},
    )
    assert approved.status_code == 302

    catalog = client.get("/recipes")
    slug = re.search(
        rb'href="/recipes/(community-[^"]+)"', catalog.data
    ).group(1).decode()
    detail = client.get(f"/recipes/{slug}")
    page = detail.get_data(as_text=True)
    assert detail.status_code == 200
    assert "50.0 g" in page
    assert "10.0 g" in page
    assert "15.0 g" in page
    assert "120.0 g" in page
    assert "102.0 g" in page
    assert "28.3 g" in page
    assert "250.0 g" in page
    assert "453.6 g" in page
    assert "0.1 g" in page
    assert re.search(
        r'class="measurement-grams" hidden>\s*100\.00 mL',
        page,
    )
    assert re.search(
        r'class="measurement-grams" hidden>\s*2\.00 scoops',
        page,
    )

    from matcha_studio.community import CommunityRecipe, CommunityRecipeIngredient

    with client.application.app_context():
        recipe = db.session.get(CommunityRecipe, int(recipe_id))
        garden_blend = db.session.scalar(
            db.select(CommunityRecipeIngredient).where(
                CommunityRecipeIngredient.community_recipe_id == recipe.id,
                CommunityRecipeIngredient.name == "Garden blend",
            )
        )
        assert str(garden_blend.quantity) == "120.00"
        assert garden_blend.unit == "mL"

    updated_factor = client.post(
        "/admin/conversions",
        data={
            "canonical_name": "Oat milk",
            "alias": "Garden blend",
            "unit": "mL",
            "grams_per_unit": "0.90000",
        },
    )
    assert updated_factor.status_code == 302
    updated_page = client.get(f"/recipes/{slug}").get_data(as_text=True)
    assert "108.0 g" in updated_page


def test_non_admin_cannot_manage_ingredient_conversion_references(client):
    _sign_in_member(client, "member@example.com", "ConversionMember")

    assert client.get("/admin/conversions").status_code == 403
    assert client.post(
        "/admin/conversions",
        data={
            "canonical_name": "Oat milk",
            "alias": "My oat milk",
            "unit": "mL",
            "grams_per_unit": "1.03",
        },
    ).status_code == 403


def test_admin_cannot_save_a_nonpositive_conversion_factor(client):
    _sign_in_member(client, "factor-admin@example.com", "FactorAdmin")
    bootstrap = client.application.test_cli_runner().invoke(
        args=["admin", "bootstrap", "factor-admin@example.com"]
    )
    assert bootstrap.exit_code == 0, bootstrap.output

    invalid = client.post(
        "/admin/conversions",
        data={
            "canonical_name": "Invalid ingredient",
            "alias": "Invalid alias",
            "unit": "cup",
            "grams_per_unit": "0",
        },
    )

    assert invalid.status_code == 400
    settings = client.get("/admin/conversions")
    assert b"Invalid ingredient" not in settings.data
