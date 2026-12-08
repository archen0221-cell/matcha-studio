"""Persist one-time Admin bootstrap state

Revision ID: d23af060
Revises: b7e5d2f0
Create Date: 2026-12-08

"""
from alembic import op
import sqlalchemy as sa


revision = "d23af060"
down_revision = "b7e5d2f0"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "admin_bootstrap",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("completed_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    op.drop_table("admin_bootstrap")
