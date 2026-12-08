"""Correct seeded matcha quantities for milk-based recipes

Revision ID: f6a1b9c3
Revises: e2819c44
Create Date: 2026-12-07

"""
from decimal import Decimal

from alembic import op
import sqlalchemy as sa


revision = "f6a1b9c3"
down_revision = "e2819c44"
branch_labels = None
depends_on = None


def _set_matcha_quantity(quantity):
    ingredients = sa.table(
        "recipe_ingredient",
        sa.column("recipe_id", sa.Integer()),
        sa.column("name", sa.String()),
        sa.column("quantity", sa.Numeric(precision=8, scale=2)),
    )
    op.execute(
        ingredients.update()
        .where(
            ingredients.c.name == "Dry matcha powder",
            ingredients.c.recipe_id.in_([1, 2, 3, 5, 6]),
        )
        .values(quantity=Decimal(quantity))
    )


def upgrade():
    _set_matcha_quantity("6.00")


def downgrade():
    _set_matcha_quantity("2.00")
