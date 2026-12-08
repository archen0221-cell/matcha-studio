"""Allow unnamed private recipe variations

Revision ID: 3c1f8a42
Revises: e4510c2d
Create Date: 2026-12-07

"""
from alembic import op
import sqlalchemy as sa


revision = "3c1f8a42"
down_revision = "e4510c2d"
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column(
        "recipe_variation",
        "name",
        existing_type=sa.String(length=80),
        existing_nullable=False,
        nullable=True,
    )


def downgrade():
    op.execute(
        sa.text(
            "UPDATE recipe_variation "
            "SET name = 'Untitled variation' "
            "WHERE name IS NULL"
        )
    )
    op.alter_column(
        "recipe_variation",
        "name",
        existing_type=sa.String(length=80),
        existing_nullable=True,
        nullable=False,
    )
