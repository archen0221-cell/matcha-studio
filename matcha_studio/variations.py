from decimal import Decimal, InvalidOperation

from flask import abort, flash, redirect, render_template, request, url_for

from matcha_studio import db
from matcha_studio.auth import _member_only, _utcnow
from matcha_studio.catalog import CuratedRecipe


class RecipeVariation(db.Model):
    __tablename__ = "recipe_variation"

    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("member.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_recipe_id = db.Column(
        db.Integer,
        db.ForeignKey("curated_recipe.id", ondelete="SET NULL"),
        nullable=True,
    )
    name = db.Column(db.String(80), nullable=True)
    source_title_snapshot = db.Column(db.String(160), nullable=False)
    source_slug_snapshot = db.Column(db.String(120), nullable=False)
    source_description_snapshot = db.Column(db.String(500), nullable=False)
    source_prep_time_minutes = db.Column(db.Integer, nullable=False)
    source_servings = db.Column(db.Integer, nullable=False)
    source_instructions = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)

    source_recipe = db.relationship(CuratedRecipe)
    ingredients = db.relationship(
        "VariationIngredient",
        back_populates="variation",
        cascade="all, delete-orphan",
        order_by="VariationIngredient.position",
    )


class VariationIngredient(db.Model):
    __tablename__ = "variation_ingredient"

    id = db.Column(db.Integer, primary_key=True)
    variation_id = db.Column(
        db.Integer,
        db.ForeignKey("recipe_variation.id", ondelete="CASCADE"),
        nullable=False,
    )
    name = db.Column(db.String(120), nullable=False)
    quantity = db.Column(db.Numeric(8, 2), nullable=False)
    unit = db.Column(db.String(40), nullable=False)
    position = db.Column(db.Integer, nullable=False)

    variation = db.relationship("RecipeVariation", back_populates="ingredients")


def register_variation_routes(app):
    def require_member(message):
        member, error, status = _member_only()
        if status == 401:
            flash(message)
            return None, redirect(url_for("login"))
        if error is not None:
            return None, (error, status)
        return member, None

    def owned_variation(variation_id, member):
        variation = db.session.scalar(
            db.select(RecipeVariation).where(
                RecipeVariation.id == variation_id,
                RecipeVariation.owner_id == member.id,
            )
        )
        if variation is None:
            abort(404)
        return variation

    @app.get("/variations")
    def variations():
        member, response = require_member(
            "Please sign in to view your private variations."
        )
        if response is not None:
            return response

        saved_variations = db.session.scalars(
            db.select(RecipeVariation)
            .where(RecipeVariation.owner_id == member.id)
            .order_by(RecipeVariation.created_at.desc(), RecipeVariation.id.desc())
        ).all()
        return render_template(
            "variations/index.html",
            variations=saved_variations,
        )

    @app.post("/recipes/<slug>/variations")
    def create_variation(slug):
        member, response = require_member(
            "Please sign in to create private variations."
        )
        if response is not None:
            return response

        source = db.session.scalar(
            db.select(CuratedRecipe).where(CuratedRecipe.slug == slug)
        )
        if source is None:
            abort(404)

        name = request.form.get("name", "").strip() or None
        if name is not None and len(name) > 80:
            abort(400, description="Variation name cannot exceed 80 characters.")

        variation = RecipeVariation(
            owner_id=member.id,
            source_recipe=source,
            name=name,
            source_title_snapshot=source.title,
            source_slug_snapshot=source.slug,
            source_description_snapshot=source.description,
            source_prep_time_minutes=source.prep_time_minutes,
            source_servings=source.servings,
            source_instructions=source.instructions,
            ingredients=[
                VariationIngredient(
                    name=ingredient.name,
                    quantity=ingredient.quantity,
                    unit=ingredient.unit,
                    position=ingredient.position,
                )
                for ingredient in source.ingredients
            ],
        )
        db.session.add(variation)
        db.session.commit()
        return redirect(
            url_for("variation_detail", variation_id=variation.id)
        )

    @app.get("/variations/<int:variation_id>")
    def variation_detail(variation_id):
        member, response = require_member(
            "Please sign in to view your private variations."
        )
        if response is not None:
            return response

        variation = owned_variation(variation_id, member)
        return render_template(
            "variations/detail.html",
            variation=variation,
        )

    @app.post("/variations/<int:variation_id>/ingredients")
    def update_variation_ingredients(variation_id):
        member, response = require_member(
            "Please sign in to edit your private variations."
        )
        if response is not None:
            return response

        variation = owned_variation(variation_id, member)
        raw_quantities = request.form.getlist("quantity")
        if len(raw_quantities) != len(variation.ingredients):
            abort(400, description="Provide a quantity for each ingredient.")

        try:
            quantities = [Decimal(value) for value in raw_quantities]
        except InvalidOperation:
            abort(400, description="Quantities must be positive numbers.")

        if any(
            not quantity.is_finite()
            or quantity <= 0
            or quantity > Decimal("999999.99")
            or quantity.as_tuple().exponent < -2
            for quantity in quantities
        ):
            abort(400, description="Quantities must be positive numbers.")

        for ingredient, quantity in zip(variation.ingredients, quantities):
            ingredient.quantity = quantity
        db.session.commit()
        return redirect(
            url_for("variation_detail", variation_id=variation.id)
        )
