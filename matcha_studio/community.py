import re
from decimal import Decimal, InvalidOperation
from secrets import token_hex

from flask import abort, flash, redirect, render_template, request, url_for

from matcha_studio import db
from matcha_studio.admin import require_admin
from matcha_studio.auth import Member, _member_only, _utcnow
from matcha_studio.catalog import CatalogTag


community_recipe_tags = db.Table(
    "community_recipe_tag",
    db.Column(
        "community_recipe_id",
        db.Integer,
        db.ForeignKey("community_recipe.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column(
        "tag_id",
        db.Integer,
        db.ForeignKey("catalog_tag.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class CommunityRecipe(db.Model):
    __tablename__ = "community_recipe"

    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("member.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    slug = db.Column(db.String(160), nullable=False, unique=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.String(500), nullable=False, default="")
    prep_time_minutes = db.Column(db.Integer, nullable=False)
    servings = db.Column(db.Integer, nullable=False)
    instructions = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="draft")
    rejection_reason = db.Column(db.String(60), nullable=True)
    rejection_explanation = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)
    submitted_at = db.Column(db.DateTime, nullable=True)
    decided_at = db.Column(db.DateTime, nullable=True)
    first_published_at = db.Column(db.DateTime, nullable=True)

    owner = db.relationship(Member)
    ingredients = db.relationship(
        "CommunityRecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="CommunityRecipeIngredient.position",
    )
    tags = db.relationship(
        CatalogTag,
        secondary=community_recipe_tags,
        order_by=CatalogTag.name,
    )


class CommunityRecipeIngredient(db.Model):
    __tablename__ = "community_recipe_ingredient"

    id = db.Column(db.Integer, primary_key=True)
    community_recipe_id = db.Column(
        db.Integer,
        db.ForeignKey("community_recipe.id", ondelete="CASCADE"),
        nullable=False,
    )
    name = db.Column(db.String(120), nullable=False)
    quantity = db.Column(db.Numeric(8, 2), nullable=False)
    unit = db.Column(db.String(40), nullable=False)
    position = db.Column(db.Integer, nullable=False)

    recipe = db.relationship("CommunityRecipe", back_populates="ingredients")


SUPPORTED_UNITS = {
    "g",
    "kg",
    "oz",
    "lb",
    "mL",
    "L",
    "tsp",
    "tbsp",
    "US cup",
    "piece",
    "Other",
}
REJECTION_REASONS = (
    "Missing information",
    "Incorrect instructions",
    "Duplicate recipe",
    "Inappropriate content",
    "Invalid ingredients",
    "Other",
)


def _require_member(message):
    member, error, status = _member_only()
    if status == 401:
        flash(message)
        return None, redirect(url_for("login"))
    if error is not None:
        return None, (error, status)
    return member, None


def _owned_recipe(recipe_id, member):
    recipe = db.session.scalar(
        db.select(CommunityRecipe).where(
            CommunityRecipe.id == recipe_id,
            CommunityRecipe.owner_id == member.id,
        )
    )
    if recipe is None:
        abort(404)
    return recipe


def _parse_recipe_form():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    instructions = request.form.get("instructions", "").strip()
    if not 1 <= len(title) <= 160 or len(description) > 500:
        abort(400, description="Provide a title up to 160 characters.")
    if not instructions:
        abort(400, description="Preparation instructions are required.")

    try:
        prep_time = int(request.form.get("prep_time_minutes", ""))
        servings = int(request.form.get("servings", ""))
    except ValueError:
        abort(400, description="Preparation time and servings must be positive.")
    if prep_time <= 0 or servings <= 0:
        abort(400, description="Preparation time and servings must be positive.")

    tag_slugs = set(request.form.getlist("tag_slugs"))
    tags = _tags_for_slugs(tag_slugs)
    if not tag_slugs or len(tags) != len(tag_slugs):
        abort(400, description="Choose at least one available recipe tag.")
    _validate_serving_tags(tag_slugs, instructions)

    names = request.form.getlist("ingredient_name")
    quantities = request.form.getlist("ingredient_quantity")
    units = request.form.getlist("ingredient_unit")
    other_units = request.form.getlist("ingredient_other_unit")
    if not (len(names) == len(quantities) == len(units) == len(other_units)):
        abort(400, description="Provide matching values for each ingredient.")

    ingredients = []
    for name, raw_quantity, selected_unit, other_unit in zip(
        names, quantities, units, other_units
    ):
        name = name.strip()
        raw_quantity = raw_quantity.strip()
        selected_unit = selected_unit.strip()
        other_unit = other_unit.strip()
        if not name and not raw_quantity and not selected_unit and not other_unit:
            continue
        if not name or not raw_quantity or not selected_unit:
            abort(400, description="Complete each ingredient line.")
        if selected_unit not in SUPPORTED_UNITS:
            abort(400, description="Select a supported unit or Other.")
        if selected_unit == "Other":
            if not other_unit or len(other_unit) > 40:
                abort(400, description="Enter a label for the Other unit.")
            selected_unit = other_unit
        try:
            quantity = Decimal(raw_quantity)
        except InvalidOperation:
            abort(400, description="Ingredient quantities must be positive.")
        if (
            not quantity.is_finite()
            or quantity <= 0
            or quantity > Decimal("999999.99")
            or quantity.as_tuple().exponent < -2
        ):
            abort(400, description="Ingredient quantities must be positive.")
        ingredients.append(
            {"name": name, "quantity": quantity, "unit": selected_unit}
        )
    if not ingredients:
        abort(400, description="Add at least one ingredient.")

    return {
        "title": title,
        "description": description,
        "prep_time_minutes": prep_time,
        "servings": servings,
        "instructions": instructions,
        "tags": tags,
        "ingredients": ingredients,
    }


def _tags_for_slugs(tag_slugs):
    tags = db.session.scalars(
        db.select(CatalogTag).where(CatalogTag.slug.in_(tag_slugs))
    ).all()

    return tags


def _validate_serving_tags(tag_slugs, instructions):
    if {"hot", "iced"}.issubset(tag_slugs):
        explicit_styles = {
            match.group(1).lower()
            for line in instructions.splitlines()
            if (
                match := re.match(
                    r"^\s*(hot|iced)\s*:\s*\S.*$",
                    line,
                    re.IGNORECASE,
                )
            )
        }
        if explicit_styles != {"hot", "iced"}:
            abort(
                400,
                description=(
                    "Hot and Iced tags require separate Hot: and Iced: "
                    "instruction lines."
                ),
            )


def _ingredient_models(form_data):
    return [
        CommunityRecipeIngredient(
            name=ingredient["name"],
            quantity=ingredient["quantity"],
            unit=ingredient["unit"],
            position=position,
        )
        for position, ingredient in enumerate(form_data["ingredients"])
    ]


def _recipe_slug(title, recipe_id):
    readable = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return f"community-{readable or 'recipe'}-{recipe_id}"


def _replace_recipe_content(recipe, form_data):
    recipe.title = form_data["title"]
    recipe.description = form_data["description"]
    recipe.prep_time_minutes = form_data["prep_time_minutes"]
    recipe.servings = form_data["servings"]
    recipe.instructions = form_data["instructions"]
    recipe.tags = form_data["tags"]
    recipe.slug = _recipe_slug(recipe.title, recipe.id)
    recipe.ingredients = _ingredient_models(form_data)


def register_community_routes(app):
    @app.get("/community-recipes/mine")
    def community_recipes_mine():
        member, response = _require_member(
            "Please sign in to view your recipe submissions."
        )
        if response is not None:
            return response

        recipes = db.session.scalars(
            db.select(CommunityRecipe)
            .where(CommunityRecipe.owner_id == member.id)
            .order_by(CommunityRecipe.created_at.desc(), CommunityRecipe.id.desc())
        ).all()
        return render_template("community/mine.html", recipes=recipes)

    @app.route("/community-recipes/new", methods=["GET", "POST"])
    def community_recipe_new():
        member, response = _require_member(
            "Please sign in to create a recipe submission."
        )
        if response is not None:
            return response

        if request.method == "POST":
            form_data = _parse_recipe_form()
            recipe = CommunityRecipe(
                owner_id=member.id,
                slug=f"pending-{token_hex(8)}",
                title=form_data["title"],
                description=form_data["description"],
                prep_time_minutes=form_data["prep_time_minutes"],
                servings=form_data["servings"],
                instructions=form_data["instructions"],
                status="draft",
                tags=form_data["tags"],
            )
            db.session.add(recipe)
            db.session.flush()
            recipe.slug = _recipe_slug(recipe.title, recipe.id)
            recipe.ingredients = _ingredient_models(form_data)
            db.session.commit()
            flash("Your recipe draft has been saved.")
            return redirect(url_for("community_recipes_mine"))

        if request.method == "GET":
            return render_template(
                "community/form.html",
                recipe=None,
                supported_units=SUPPORTED_UNITS - {"Other"},
                tags=db.session.scalars(
                    db.select(CatalogTag).order_by(CatalogTag.name)
                ).all(),
            )

    @app.route("/community-recipes/<int:recipe_id>/edit", methods=["GET", "POST"])
    def community_recipe_edit(recipe_id):
        member, response = _require_member(
            "Please sign in to edit your recipe submissions."
        )
        if response is not None:
            return response

        recipe = _owned_recipe(recipe_id, member)
        if recipe.status not in {"draft", "rejected"}:
            abort(409, description="Only Draft or Rejected submissions can be edited.")
        if request.method == "POST":
            _replace_recipe_content(recipe, _parse_recipe_form())
            db.session.commit()
            flash("Your recipe draft has been updated.")
            return redirect(url_for("community_recipes_mine"))

        return render_template(
            "community/form.html",
            recipe=recipe,
            supported_units=SUPPORTED_UNITS - {"Other"},
            tags=db.session.scalars(
                db.select(CatalogTag).order_by(CatalogTag.name)
            ).all(),
        )

    @app.post("/community-recipes/<int:recipe_id>/submit")
    def community_recipe_submit(recipe_id):
        member, response = _require_member(
            "Please sign in to submit a recipe for review."
        )
        if response is not None:
            return response

        recipe = _owned_recipe(recipe_id, member)
        if recipe.status not in {"draft", "rejected"}:
            abort(409, description="Only Draft or Rejected submissions can be sent.")
        recipe.status = "pending"
        recipe.submitted_at = _utcnow()
        recipe.decided_at = None
        recipe.rejection_reason = None
        recipe.rejection_explanation = None
        db.session.commit()
        flash("Your recipe has been submitted for review.")
        return redirect(url_for("community_recipes_mine"))

    @app.post("/community-recipes/<int:recipe_id>/withdraw")
    def community_recipe_withdraw(recipe_id):
        member, response = _require_member(
            "Please sign in to withdraw a recipe submission."
        )
        if response is not None:
            return response

        recipe = _owned_recipe(recipe_id, member)
        if recipe.status != "pending":
            abort(409, description="Only Pending submissions can be withdrawn.")
        recipe.status = "draft"
        recipe.submitted_at = None
        db.session.commit()
        flash("Your recipe is back in Draft.")
        return redirect(url_for("community_recipes_mine"))

    @app.post("/community-recipes/<int:recipe_id>/delete")
    def community_recipe_delete(recipe_id):
        member, response = _require_member(
            "Please sign in to delete a recipe submission."
        )
        if response is not None:
            return response

        recipe = _owned_recipe(recipe_id, member)
        if recipe.status not in {"draft", "rejected"}:
            abort(409, description="Only Draft or Rejected submissions can be deleted.")
        db.session.delete(recipe)
        db.session.commit()
        flash("Your recipe submission has been deleted.")
        return redirect(url_for("community_recipes_mine"))

    @app.get("/admin/community-recipes")
    def admin_community_recipes():
        require_admin()
        pending_recipes = db.session.scalars(
            db.select(CommunityRecipe)
            .where(CommunityRecipe.status == "pending")
            .order_by(CommunityRecipe.submitted_at, CommunityRecipe.id)
        ).all()
        return render_template(
            "community/admin_queue.html",
            recipes=pending_recipes,
        )

    @app.get("/admin/community-recipes/<int:recipe_id>")
    def admin_community_recipe_review(recipe_id):
        require_admin()
        recipe = db.session.scalar(
            db.select(CommunityRecipe).where(
                CommunityRecipe.id == recipe_id,
                CommunityRecipe.status == "pending",
            )
        )
        if recipe is None:
            abort(404)
        return render_template(
            "community/admin_review.html",
            recipe=recipe,
            tags=db.session.scalars(
                db.select(CatalogTag).order_by(CatalogTag.name)
            ).all(),
            rejection_reasons=REJECTION_REASONS,
        )

    @app.post("/admin/community-recipes/<int:recipe_id>/approve")
    def admin_approve_community_recipe(recipe_id):
        admin_member = require_admin()
        recipe = db.session.get(CommunityRecipe, recipe_id)
        if recipe is None or recipe.status != "pending":
            abort(404)
        if recipe.owner_id == admin_member.id:
            abort(403)

        tag_slugs = set(request.form.getlist("tag_slugs"))
        tags = _tags_for_slugs(tag_slugs)
        if not tag_slugs or len(tags) != len(tag_slugs):
            abort(400, description="Confirm at least one available recipe tag.")
        _validate_serving_tags(tag_slugs, recipe.instructions)

        recipe.tags = tags
        recipe.status = "approved"
        recipe.decided_at = _utcnow()
        recipe.first_published_at = recipe.decided_at
        recipe.rejection_reason = None
        recipe.rejection_explanation = None
        db.session.commit()
        flash("The community recipe is now public.")
        return redirect(url_for("admin_community_recipes"))

    @app.post("/admin/community-recipes/<int:recipe_id>/reject")
    def admin_reject_community_recipe(recipe_id):
        admin_member = require_admin()
        recipe = db.session.get(CommunityRecipe, recipe_id)
        if recipe is None or recipe.status != "pending":
            abort(404)
        if recipe.owner_id == admin_member.id:
            abort(403)

        reason = request.form.get("reason", "").strip()
        explanation = request.form.get("explanation", "").strip()
        if reason not in REJECTION_REASONS:
            abort(400, description="Choose a valid rejection reason.")
        if reason == "Other" and not explanation:
            abort(400, description="Explain the Other rejection reason.")

        recipe.status = "rejected"
        recipe.rejection_reason = reason
        recipe.rejection_explanation = explanation or None
        recipe.decided_at = _utcnow()
        db.session.commit()
        flash("The submission was rejected with feedback for its creator.")
        return redirect(url_for("admin_community_recipes"))
