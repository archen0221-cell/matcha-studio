"""Add reliable ingredient conversion references

Revision ID: e4510c2d
Revises: d23af060
Create Date: 2026-12-08

"""
from alembic import op
import sqlalchemy as sa


revision = "e4510c2d"
down_revision = "d23af060"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "conversion_ingredient",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_table(
        "conversion_ingredient_alias",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ingredient_id", sa.Integer(), nullable=False),
        sa.Column("alias", sa.String(length=120), nullable=False),
        sa.ForeignKeyConstraint(
            ["ingredient_id"],
            ["conversion_ingredient.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("alias"),
    )
    op.create_index(
        "ix_conversion_ingredient_alias_ingredient_id",
        "conversion_ingredient_alias",
        ["ingredient_id"],
        unique=False,
    )
    op.create_table(
        "ingredient_conversion_factor",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ingredient_id", sa.Integer(), nullable=False),
        sa.Column("unit", sa.String(length=40), nullable=False),
        sa.Column("grams_per_unit", sa.Numeric(precision=12, scale=4), nullable=False),
        sa.ForeignKeyConstraint(
            ["ingredient_id"],
            ["conversion_ingredient.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "ingredient_id",
            "unit",
            name="uq_ingredient_conversion_factor_unit",
        ),
    )
    op.create_index(
        "ix_ingredient_conversion_factor_ingredient_id",
        "ingredient_conversion_factor",
        ["ingredient_id"],
        unique=False,
    )
    ingredients = sa.table(
        "conversion_ingredient",
        sa.column("id", sa.Integer()),
        sa.column("name", sa.String()),
    )
    aliases = sa.table(
        "conversion_ingredient_alias",
        sa.column("id", sa.Integer()),
        sa.column("ingredient_id", sa.Integer()),
        sa.column("alias", sa.String()),
    )
    op.bulk_insert(ingredients, [{"id": 1, "name": "Water"}])
    op.bulk_insert(
        aliases,
        [{"id": 1, "ingredient_id": 1, "alias": "Hot water"}],
    )


def downgrade():
    op.drop_index(
        "ix_ingredient_conversion_factor_ingredient_id",
        table_name="ingredient_conversion_factor",
    )
    op.drop_table("ingredient_conversion_factor")
    op.drop_index(
        "ix_conversion_ingredient_alias_ingredient_id",
        table_name="conversion_ingredient_alias",
    )
    op.drop_table("conversion_ingredient_alias")
    op.drop_table("conversion_ingredient")
