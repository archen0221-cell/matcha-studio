from flask import abort, render_template, request
from sqlalchemy import or_

from matcha_studio import db


recipe_tags = db.Table(
    "recipe_tag",
    db.Column("recipe_id", db.Integer, db.ForeignKey("curated_recipe.id"), primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("catalog_tag.id"), primary_key=True),
)


class CuratedRecipe(db.Model):
    __tablename__ = "curated_recipe"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(120), nullable=False, unique=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.String(500), nullable=False)
    prep_time_minutes = db.Column(db.Integer, nullable=False)
    servings = db.Column(db.Integer, nullable=False)
    instructions = db.Column(db.Text, nullable=False)
    first_published_at = db.Column(db.DateTime, nullable=False)

    ingredients = db.relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="RecipeIngredient.position",
    )
    tags = db.relationship(
        "CatalogTag",
        secondary=recipe_tags,
        back_populates="recipes",
        order_by="CatalogTag.name",
    )


class RecipeIngredient(db.Model):
    __tablename__ = "recipe_ingredient"

    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(db.Integer, db.ForeignKey("curated_recipe.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    quantity = db.Column(db.Numeric(8, 2), nullable=False)
    unit = db.Column(db.String(40), nullable=False)
    position = db.Column(db.Integer, nullable=False)

    recipe = db.relationship("CuratedRecipe", back_populates="ingredients")


class CatalogTag(db.Model):
    __tablename__ = "catalog_tag"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40), nullable=False, unique=True)
    slug = db.Column(db.String(40), nullable=False, unique=True)

    recipes = db.relationship(
        "CuratedRecipe",
        secondary=recipe_tags,
        back_populates="tags",
    )


def register_catalog_routes(app):
    @app.get("/recipes")
    def recipe_catalog():
        from matcha_studio.community import (
            CommunityRecipe,
            CommunityRecipeIngredient,
        )

        search_text = request.args.get("q", "").strip()
        recipes_query = db.select(CuratedRecipe)
        community_query = db.select(CommunityRecipe).where(
            CommunityRecipe.status == "approved"
        )
        if search_text:
            search_pattern = f"%{search_text}%"
            recipes_query = recipes_query.where(
                or_(
                    CuratedRecipe.title.ilike(search_pattern),
                    CuratedRecipe.ingredients.any(
                        RecipeIngredient.name.ilike(search_pattern)
                    ),
                )
            )
            community_query = community_query.where(
                or_(
                    CommunityRecipe.title.ilike(search_pattern),
                    CommunityRecipe.ingredients.any(
                        CommunityRecipeIngredient.name.ilike(search_pattern)
                    ),
                )
            )

        recipes = db.session.scalars(
            recipes_query.order_by(CuratedRecipe.title)
        ).all()
        recipes.extend(
            db.session.scalars(
                community_query.order_by(CommunityRecipe.title)
            ).all()
        )
        recipes.sort(key=lambda recipe: recipe.title.casefold())
        return render_template(
            "catalog/index.html",
            recipes=recipes,
            search_text=search_text,
        )

    @app.get("/recipes/<slug>")
    def recipe_detail(slug):
        from matcha_studio.community import CommunityRecipe

        recipe = db.session.scalar(
            db.select(CuratedRecipe).where(CuratedRecipe.slug == slug)
        )
        is_community_recipe = False
        if recipe is None:
            recipe = db.session.scalar(
                db.select(CommunityRecipe).where(
                    CommunityRecipe.slug == slug,
                    CommunityRecipe.status == "approved",
                )
            )
            is_community_recipe = recipe is not None
        if recipe is None:
            abort(404)

        from matcha_studio.conversions import grams_for_ingredient

        is_favorited = False
        if not is_community_recipe:
            from matcha_studio.auth import _member_only
            from matcha_studio.favorites import _favorites_for

            member, error, _ = _member_only()
            collection = _favorites_for(member) if error is None else None
            is_favorited = collection is not None and recipe in collection.recipes
        return render_template(
            "catalog/detail.html",
            recipe=recipe,
            steps=recipe.instructions.splitlines(),
            is_favorited=is_favorited,
            is_community_recipe=is_community_recipe,
            gram_values=[
                grams_for_ingredient(ingredient)
                for ingredient in recipe.ingredients
            ],
        )
