"""Add private community recipe drafts

Revision ID: b7e5d2f0
Revises: a5d19c7e
Create Date: 2026-12-08

"""
from alembic import op
import sqlalchemy as sa


revision = "b7e5d2f0"
down_revision = "a5d19c7e"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "community_recipe",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=160), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=False),
        sa.Column("prep_time_minutes", sa.Integer(), nullable=False),
        sa.Column("servings", sa.Integer(), nullable=False),
        sa.Column("instructions", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("rejection_reason", sa.String(length=60), nullable=True),
        sa.Column("rejection_explanation", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("submitted_at", sa.DateTime(), nullable=True),
        sa.Column("decided_at", sa.DateTime(), nullable=True),
        sa.Column("first_published_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["owner_id"], ["member.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index(
        "ix_community_recipe_owner_id",
        "community_recipe",
        ["owner_id"],
        unique=False,
    )
    op.create_table(
        "community_recipe_ingredient",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("community_recipe_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("unit", sa.String(length=40), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["community_recipe_id"],
            ["community_recipe.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "community_recipe_tag",
        sa.Column("community_recipe_id", sa.Integer(), nullable=False),
        sa.Column("tag_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["community_recipe_id"],
            ["community_recipe.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["tag_id"], ["catalog_tag.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("community_recipe_id", "tag_id"),
    )


def downgrade():
    op.drop_table("community_recipe_tag")
    op.drop_table("community_recipe_ingredient")
    op.drop_index("ix_community_recipe_owner_id", table_name="community_recipe")
    op.drop_table("community_recipe")
