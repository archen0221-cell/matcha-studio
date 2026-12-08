"""Create a private Favorites collection for each Member

Revision ID: d741a5f2
Revises: c19a4d75
Create Date: 2026-12-07

"""
from alembic import op
import sqlalchemy as sa


revision = "d741a5f2"
down_revision = "c19a4d75"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "favorites_collection",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("member_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=40), nullable=False),
        sa.ForeignKeyConstraint(["member_id"], ["member.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("member_id"),
    )
    op.create_table(
        "favorites_recipe",
        sa.Column("favorites_collection_id", sa.Integer(), nullable=False),
        sa.Column("recipe_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["favorites_collection_id"],
            ["favorites_collection.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["recipe_id"], ["curated_recipe.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("favorites_collection_id", "recipe_id"),
    )
    op.execute(
        sa.text(
            "INSERT INTO favorites_collection (member_id, name) "
            "SELECT id, 'Favorites' FROM member"
        )
    )


def downgrade():
    op.drop_table("favorites_recipe")
    op.drop_table("favorites_collection")
