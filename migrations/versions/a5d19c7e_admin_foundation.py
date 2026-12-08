"""Add the initial Admin designation

Revision ID: a5d19c7e
Revises: f6a1b9c3
Create Date: 2026-12-08

"""
from alembic import op
import sqlalchemy as sa


revision = "a5d19c7e"
down_revision = "f6a1b9c3"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "member",
        sa.Column(
            "is_admin",
            sa.Boolean(),
            server_default=sa.false(),
            nullable=False,
        ),
    )
    op.alter_column("member", "is_admin", server_default=None)


def downgrade():
    op.drop_column("member", "is_admin")
