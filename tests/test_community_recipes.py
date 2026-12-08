import re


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


def _login_member(client, email):
    return client.post(
        "/login",
        data={"email": email, "password": "StrongPass!123"},
    )


def _bootstrap_admin(client, email, display_name):
    _sign_in_member(client, email, display_name)
    result = client.application.test_cli_runner().invoke(
        args=["admin", "bootstrap", email]
    )
    assert result.exit_code == 0, result.output


def _draft_form(title="My Citrus Matcha"):
    return {
        "title": title,
        "description": "Bright and gently sweet.",
        "prep_time_minutes": "8",
        "servings": "2",
        "instructions": "Whisk the matcha.\nAdd the citrus.",
        "tag_slugs": ["classic"],
        "ingredient_name": ["Dry matcha powder", "Water"],
        "ingredient_quantity": ["4", "60"],
        "ingredient_unit": ["g", "mL"],
        "ingredient_other_unit": ["", ""],
    }


def test_member_can_create_a_private_draft_visible_only_to_its_owner(client):
    _sign_in_member(client, "creator@example.com", "RecipeCreator")

    created = client.post(
        "/community-recipes/new",
        data=_draft_form(),
        follow_redirects=False,
    )

    assert created.status_code == 302
    submissions = client.get("/community-recipes/mine")
    assert submissions.status_code == 200
    assert b"My Citrus Matcha" in submissions.data
    assert b"Draft" in submissions.data
    match = re.search(rb'href="/community-recipes/(\d+)/edit"', submissions.data)
    assert match is not None
    recipe_id = match.group(1).decode()

    public_catalog = client.get("/recipes")
    assert b"My Citrus Matcha" not in public_catalog.data
    client.post("/logout")
    assert client.get("/community-recipes/mine").status_code == 302

    _sign_in_member(client, "visitor@example.com", "RecipeVisitor")
    assert client.get(
        f"/community-recipes/{recipe_id}/edit"
    ).status_code == 404


def test_guest_is_prompted_to_sign_in_before_creating_a_recipe(client):
    response = client.get("/community-recipes/new", follow_redirects=True)

    assert response.status_code == 200
    assert b"Please sign in to create a recipe submission." in response.data


def test_other_ingredient_unit_requires_a_custom_label(client):
    _sign_in_member(client, "units@example.com", "UnitMember")
    form = _draft_form("Custom Unit Matcha")
    form["ingredient_unit"] = ["Other", "mL"]
    form["ingredient_other_unit"] = ["pinch", ""]
    form["ingredient_quantity"] = ["1", "60"]

    accepted = client.post("/community-recipes/new", data=form)
    assert accepted.status_code == 302

    incomplete = _draft_form("Missing Unit Label")
    incomplete["ingredient_unit"] = ["Other", "mL"]
    incomplete["ingredient_other_unit"] = ["", ""]
    assert client.post(
        "/community-recipes/new", data=incomplete
    ).status_code == 400


def test_hot_and_iced_tags_require_explicit_instructions_for_both_styles(client):
    _sign_in_member(client, "styles@example.com", "ServingStyleMember")
    form = _draft_form("Hot and Iced Matcha")
    form["tag_slugs"] = ["hot", "iced"]
    form["instructions"] = "Serve hot, and add ice if the drink becomes warm."

    unsupported = client.post("/community-recipes/new", data=form)
    assert unsupported.status_code == 400

    form["instructions"] = "Hot: serve after whisking.\nIced: pour over ice."
    supported = client.post("/community-recipes/new", data=form)
    assert supported.status_code == 302


def test_member_can_submit_withdraw_and_edit_a_pending_draft(client):
    _sign_in_member(client, "submitter@example.com", "RecipeSubmitter")
    client.post("/community-recipes/new", data=_draft_form())
    submissions = client.get("/community-recipes/mine")
    recipe_id = re.search(
        rb'href="/community-recipes/(\d+)/edit"', submissions.data
    ).group(1).decode()

    submitted = client.post(f"/community-recipes/{recipe_id}/submit")
    assert submitted.status_code == 302
    assert b"Pending" in client.get("/community-recipes/mine").data
    assert b"My Citrus Matcha" not in client.get("/recipes").data
    assert client.post(
        f"/community-recipes/{recipe_id}/edit",
        data=_draft_form("Changed while pending"),
    ).status_code == 409
    assert client.post(
        f"/community-recipes/{recipe_id}/delete"
    ).status_code == 409

    withdrawn = client.post(f"/community-recipes/{recipe_id}/withdraw")
    assert withdrawn.status_code == 302
    assert b"Draft" in client.get("/community-recipes/mine").data


def test_admin_can_approve_a_pending_recipe_for_public_discovery(client):
    _sign_in_member(client, "author@example.com", "RecipeAuthor")
    form = _draft_form("Garden Matcha")
    form["tag_slugs"] = ["fruity"]
    client.post("/community-recipes/new", data=form)
    submissions = client.get("/community-recipes/mine")
    recipe_id = re.search(
        rb'href="/community-recipes/(\d+)/edit"', submissions.data
    ).group(1).decode()
    client.post(f"/community-recipes/{recipe_id}/submit")
    client.post("/logout")

    _bootstrap_admin(client, "admin@example.com", "CatalogAdmin")
    queue = client.get("/admin/community-recipes")
    assert queue.status_code == 200
    assert b"Garden Matcha" in queue.data

    approved = client.post(
        f"/admin/community-recipes/{recipe_id}/approve",
        data={"tag_slugs": ["classic"]},
    )
    assert approved.status_code == 302
    catalog = client.get("/recipes")
    assert b"Garden Matcha" in catalog.data
    match = re.search(
        rb'href="/recipes/(community-[^"]+)"', catalog.data
    )
    assert match is not None
    detail = client.get(f"/recipes/{match.group(1).decode()}")
    assert detail.status_code == 200
    assert b"Dry matcha powder" in detail.data
    assert b"Whisk the matcha." in detail.data
    assert b"Classic" in detail.data
    assert b"Fruity" not in detail.data


def test_admin_rejection_feedback_can_be_resubmitted_by_the_creator(client):
    _sign_in_member(client, "rejected-author@example.com", "RejectedAuthor")
    client.post("/community-recipes/new", data=_draft_form("Rose Matcha"))
    submissions = client.get("/community-recipes/mine")
    recipe_id = re.search(
        rb'href="/community-recipes/(\d+)/edit"', submissions.data
    ).group(1).decode()
    client.post(f"/community-recipes/{recipe_id}/submit")
    client.post("/logout")

    _bootstrap_admin(client, "reviewer@example.com", "RecipeReviewer")
    missing_explanation = client.post(
        f"/admin/community-recipes/{recipe_id}/reject",
        data={"reason": "Other"},
    )
    assert missing_explanation.status_code == 400
    rejected = client.post(
        f"/admin/community-recipes/{recipe_id}/reject",
        data={"reason": "Other", "explanation": "Please clarify the infusion."},
    )
    assert rejected.status_code == 302
    client.post("/logout")

    _login_member(client, "rejected-author@example.com")
    submissions = client.get("/community-recipes/mine")
    assert b"Other" in submissions.data
    assert b"Please clarify the infusion." in submissions.data
    updated = client.post(
        f"/community-recipes/{recipe_id}/edit",
        data=_draft_form("Rose Matcha, clarified"),
    )
    assert updated.status_code == 302
    resubmitted = client.post(f"/community-recipes/{recipe_id}/submit")
    assert resubmitted.status_code == 302
    submissions = client.get("/community-recipes/mine")
    assert b"Pending" in submissions.data
    assert b"Rose Matcha, clarified" in submissions.data


def test_non_admin_cannot_moderate_and_admin_cannot_decide_own_recipe(client):
    _bootstrap_admin(client, "self-admin@example.com", "SelfAdmin")
    client.post("/community-recipes/new", data=_draft_form("Admin's Matcha"))
    submissions = client.get("/community-recipes/mine")
    recipe_id = re.search(
        rb'href="/community-recipes/(\d+)/edit"', submissions.data
    ).group(1).decode()
    client.post(f"/community-recipes/{recipe_id}/submit")
    assert client.post(
        f"/admin/community-recipes/{recipe_id}/approve",
        data={"tag_slugs": ["classic"]},
    ).status_code == 403
    assert client.post(
        f"/admin/community-recipes/{recipe_id}/reject",
        data={"reason": "Missing information"},
    ).status_code == 403

    client.post("/logout")
    _sign_in_member(client, "ordinary@example.com", "OrdinaryMember")
    assert client.get("/admin/community-recipes").status_code == 403
