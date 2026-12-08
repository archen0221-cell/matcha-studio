"""Add private recipe variations and ingredient snapshots

Revision ID: e2819c44
Revises: d741a5f2
Create Date: 2026-12-07

"""
from alembic import op
import sqlalchemy as sa


revision = "e2819c44"
down_revision = "d741a5f2"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "recipe_variation",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("source_recipe_id", sa.Integer(), nullable=True),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("source_title_snapshot", sa.String(length=160), nullable=False),
        sa.Column("source_slug_snapshot", sa.String(length=120), nullable=False),
        sa.Column("source_description_snapshot", sa.String(length=500), nullable=False),
        sa.Column("source_prep_time_minutes", sa.Integer(), nullable=False),
        sa.Column("source_servings", sa.Integer(), nullable=False),
        sa.Column("source_instructions", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["owner_id"], ["member.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["source_recipe_id"],
            ["curated_recipe.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_recipe_variation_owner_id",
        "recipe_variation",
        ["owner_id"],
    )
    op.create_table(
        "variation_ingredient",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("variation_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("unit", sa.String(length=40), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["variation_id"],
            ["recipe_variation.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    op.drop_table("variation_ingredient")
    op.drop_index("ix_recipe_variation_owner_id", table_name="recipe_variation")
    op.drop_table("recipe_variation")
