from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from flask import abort, flash, redirect, render_template, request, url_for
from sqlalchemy import UniqueConstraint, func

from matcha_studio import db
from matcha_studio.admin import require_admin


class ConversionIngredient(db.Model):
    __tablename__ = "conversion_ingredient"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)

    aliases = db.relationship(
        "IngredientAlias",
        back_populates="ingredient",
        cascade="all, delete-orphan",
        order_by="IngredientAlias.alias",
    )
    factors = db.relationship(
        "IngredientConversionFactor",
        back_populates="ingredient",
        cascade="all, delete-orphan",
        order_by="IngredientConversionFactor.unit",
    )


class IngredientAlias(db.Model):
    __tablename__ = "conversion_ingredient_alias"

    id = db.Column(db.Integer, primary_key=True)
    ingredient_id = db.Column(
        db.Integer,
        db.ForeignKey("conversion_ingredient.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    alias = db.Column(db.String(120), nullable=False, unique=True)

    ingredient = db.relationship("ConversionIngredient", back_populates="aliases")


class IngredientConversionFactor(db.Model):
    __tablename__ = "ingredient_conversion_factor"
    __table_args__ = (
        UniqueConstraint(
            "ingredient_id",
            "unit",
            name="uq_ingredient_conversion_factor_unit",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    ingredient_id = db.Column(
        db.Integer,
        db.ForeignKey("conversion_ingredient.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    unit = db.Column(db.String(40), nullable=False)
    grams_per_unit = db.Column(db.Numeric(12, 4), nullable=False)

    ingredient = db.relationship("ConversionIngredient", back_populates="factors")


MASS_GRAMS_PER_UNIT = {
    "g": Decimal("1"),
    "gram": Decimal("1"),
    "grams": Decimal("1"),
    "kg": Decimal("1000"),
    "kilogram": Decimal("1000"),
    "kilograms": Decimal("1000"),
    "oz": Decimal("28.349523125"),
    "ounce": Decimal("28.349523125"),
    "ounces": Decimal("28.349523125"),
    "lb": Decimal("453.59237"),
    "lbs": Decimal("453.59237"),
    "pound": Decimal("453.59237"),
    "pounds": Decimal("453.59237"),
}
VOLUME_MILLILITERS_PER_UNIT = {
    "ml": Decimal("1"),
    "milliliter": Decimal("1"),
    "milliliters": Decimal("1"),
    "l": Decimal("1000"),
    "liter": Decimal("1000"),
    "liters": Decimal("1000"),
    "tsp": Decimal("5"),
    "teaspoon": Decimal("5"),
    "teaspoons": Decimal("5"),
    "tbsp": Decimal("15"),
    "tablespoon": Decimal("15"),
    "tablespoons": Decimal("15"),
    "us cup": Decimal("240"),
}


def _normalize(value):
    return " ".join(value.strip().casefold().split())


def _canonical_ingredient(name):
    normalized_name = _normalize(name)
    ingredient = db.session.scalar(
        db.select(ConversionIngredient).where(
            func.lower(ConversionIngredient.name) == normalized_name
        )
    )
    if ingredient is not None:
        return ingredient
    alias = db.session.scalar(
        db.select(IngredientAlias).where(
            func.lower(IngredientAlias.alias) == normalized_name
        )
    )
    return alias.ingredient if alias is not None else None


def grams_for_ingredient(ingredient_line):
    quantity = Decimal(str(ingredient_line.quantity))
    unit = _normalize(ingredient_line.unit)
    mass_factor = MASS_GRAMS_PER_UNIT.get(unit)
    if mass_factor is not None:
        return (quantity * mass_factor).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP
        )

    canonical = _canonical_ingredient(ingredient_line.name)
    volume_factor = VOLUME_MILLILITERS_PER_UNIT.get(unit)
    if canonical is not None and _normalize(canonical.name) == "water":
        if volume_factor is not None:
            return (quantity * volume_factor).quantize(
                Decimal("0.1"), rounding=ROUND_HALF_UP
            )

    if canonical is None:
        return None
    factor = db.session.scalar(
        db.select(IngredientConversionFactor).where(
            IngredientConversionFactor.ingredient_id == canonical.id,
            func.lower(IngredientConversionFactor.unit) == unit,
        )
    )
    if factor is None:
        return None
    return (quantity * factor.grams_per_unit).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )


def register_conversion_routes(app):
    @app.get("/admin/conversions")
    def admin_conversion_settings():
        require_admin()
        ingredients = db.session.scalars(
            db.select(ConversionIngredient).order_by(ConversionIngredient.name)
        ).all()
        return render_template(
            "conversions/admin.html",
            ingredients=ingredients,
        )

    @app.post("/admin/conversions")
    def save_conversion_reference():
        require_admin()
        canonical_name = " ".join(
            request.form.get("canonical_name", "").strip().split()
        )
        alias_name = " ".join(request.form.get("alias", "").strip().split())
        raw_unit = request.form.get("unit", "").strip()
        raw_factor = request.form.get("grams_per_unit", "").strip()
        if not canonical_name or len(canonical_name) > 120:
            abort(400, description="Enter a canonical ingredient name.")
        if not alias_name or len(alias_name) > 120:
            abort(400, description="Enter an ingredient alias.")
        if bool(raw_unit) != bool(raw_factor):
            abort(400, description="Provide both a unit and its gram factor.")

        factor_value = None
        if raw_factor:
            try:
                factor_value = Decimal(raw_factor)
            except InvalidOperation:
                abort(400, description="The gram factor must be a positive number.")
            if (
                not factor_value.is_finite()
                or factor_value <= 0
                or factor_value > Decimal("99999999.9999")
                or factor_value.normalize().as_tuple().exponent < -4
            ):
                abort(400, description="The gram factor must be a positive number.")
        if len(raw_unit) > 40:
            abort(400, description="The unit label cannot exceed 40 characters.")

        canonical_key = _normalize(canonical_name)
        unit_key = _normalize(raw_unit) if raw_unit else ""
        if unit_key in MASS_GRAMS_PER_UNIT:
            abort(400, description="Mass units use standard conversions.")
        if canonical_key == "water" and unit_key in VOLUME_MILLILITERS_PER_UNIT:
            abort(400, description="Water uses standard volume conversions.")
        ingredient = db.session.scalar(
            db.select(ConversionIngredient).where(
                func.lower(ConversionIngredient.name) == canonical_key
            )
        )
        if ingredient is None:
            ingredient = ConversionIngredient(name=canonical_name)
            db.session.add(ingredient)
            db.session.flush()

        alias_key = _normalize(alias_name)
        alias = db.session.scalar(
            db.select(IngredientAlias).where(
                func.lower(IngredientAlias.alias) == alias_key
            )
        )
        if alias is None:
            alias = IngredientAlias(alias=alias_name, ingredient=ingredient)
            db.session.add(alias)
        else:
            alias.ingredient = ingredient

        if factor_value is not None:
            factor = db.session.scalar(
                db.select(IngredientConversionFactor).where(
                    IngredientConversionFactor.ingredient_id == ingredient.id,
                    func.lower(IngredientConversionFactor.unit) == unit_key,
                )
            )
            if factor is None:
                factor = IngredientConversionFactor(
                    ingredient=ingredient,
                    unit=unit_key,
                    grams_per_unit=factor_value,
                )
                db.session.add(factor)
            else:
                factor.grams_per_unit = factor_value

        db.session.commit()
        flash("Ingredient conversion reference saved.")
        return redirect(url_for("admin_conversion_settings"))

    @app.post("/admin/conversions/aliases/<int:alias_id>/delete")
    def delete_conversion_alias(alias_id):
        require_admin()
        alias = db.session.get(IngredientAlias, alias_id)
        if alias is None:
            abort(404)
        db.session.delete(alias)
        db.session.commit()
        flash("Ingredient alias removed.")
        return redirect(url_for("admin_conversion_settings"))

    @app.post("/admin/conversions/factors/<int:factor_id>/delete")
    def delete_conversion_factor(factor_id):
        require_admin()
        factor = db.session.get(IngredientConversionFactor, factor_id)
        if factor is None:
            abort(404)
        db.session.delete(factor)
        db.session.commit()
        flash("Ingredient conversion factor removed.")
        return redirect(url_for("admin_conversion_settings"))
