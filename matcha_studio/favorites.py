from flask import abort, flash, redirect, render_template, request, url_for
from sqlalchemy.exc import IntegrityError

from matcha_studio import db
from matcha_studio.auth import Member, _member_only
from matcha_studio.catalog import CuratedRecipe


favorites_recipe = db.Table(
    "favorites_recipe",
    db.Column(
        "favorites_collection_id",
        db.Integer,
        db.ForeignKey("favorites_collection.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column(
        "recipe_id",
        db.Integer,
        db.ForeignKey("curated_recipe.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class FavoritesCollection(db.Model):
    __tablename__ = "favorites_collection"

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(
        db.Integer,
        db.ForeignKey("member.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    name = db.Column(db.String(40), nullable=False, default="Favorites")

    member = db.relationship(Member)
    recipes = db.relationship(
        CuratedRecipe,
        secondary=favorites_recipe,
        order_by=CuratedRecipe.title,
    )


def _favorites_for(member):
    collection = db.session.scalar(
        db.select(FavoritesCollection).where(
            FavoritesCollection.member_id == member.id
        )
    )
    if collection is None:
        raise RuntimeError(
            f"Member {member.id} is missing the required Favorites collection"
        )
    return collection


def _require_member(message):
    member, error, status = _member_only()
    if status == 401:
        flash(message)
        return None, redirect(url_for("login"))
    if error is not None:
        return None, (error, status)
    return member, None


def register_favorites_routes(app):
    @app.get("/favorites")
    def favorites():
        member, response = _require_member("Please sign in to view your Favorites.")
        if response is not None:
            return response

        collection = _favorites_for(member)
        return render_template(
            "favorites/index.html",
            collection=collection,
        )

    @app.post("/recipes/<slug>/favorite")
    def add_favorite(slug):
        member, response = _require_member(
            "Please sign in to add recipes to Favorites."
        )
        if response is not None:
            return response

        recipe = db.session.scalar(
            db.select(CuratedRecipe).where(CuratedRecipe.slug == slug)
        )
        if recipe is None:
            abort(404)

        collection = _favorites_for(member)
        if recipe not in collection.recipes:
            collection.recipes.append(recipe)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                if recipe not in _favorites_for(member).recipes:
                    raise
        return redirect(url_for("recipe_detail", slug=slug))

    @app.post("/recipes/<slug>/unfavorite")
    def remove_favorite(slug):
        member, response = _require_member(
            "Please sign in to update your Favorites."
        )
        if response is not None:
            return response

        recipe = db.session.scalar(
            db.select(CuratedRecipe).where(CuratedRecipe.slug == slug)
        )
        if recipe is None:
            abort(404)

        collection = _favorites_for(member)
        if recipe in collection.recipes:
            collection.recipes.remove(recipe)
            db.session.commit()

        if request.form.get("return_to") == "favorites":
            return redirect(url_for("favorites"))
        return redirect(url_for("recipe_detail", slug=slug))
