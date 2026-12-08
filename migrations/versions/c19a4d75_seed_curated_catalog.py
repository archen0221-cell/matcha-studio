"""Seed the initial curated recipe catalog

Revision ID: c19a4d75
Revises: b8f2ac71
Create Date: 2026-12-07

"""
from datetime import datetime
from decimal import Decimal

from alembic import op
import sqlalchemy as sa


revision = "c19a4d75"
down_revision = "b8f2ac71"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "catalog_tag",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=40), nullable=False),
        sa.Column("slug", sa.String(length=40), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        sa.UniqueConstraint("slug"),
    )
    op.create_table(
        "curated_recipe",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=False),
        sa.Column("prep_time_minutes", sa.Integer(), nullable=False),
        sa.Column("servings", sa.Integer(), nullable=False),
        sa.Column("instructions", sa.Text(), nullable=False),
        sa.Column("first_published_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_table(
        "recipe_ingredient",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("recipe_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("unit", sa.String(length=40), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["recipe_id"], ["curated_recipe.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "recipe_tag",
        sa.Column("recipe_id", sa.Integer(), nullable=False),
        sa.Column("tag_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["recipe_id"], ["curated_recipe.id"]),
        sa.ForeignKeyConstraint(["tag_id"], ["catalog_tag.id"]),
        sa.PrimaryKeyConstraint("recipe_id", "tag_id"),
    )

    tags_table = sa.table(
        "catalog_tag",
        sa.column("id", sa.Integer()),
        sa.column("name", sa.String()),
        sa.column("slug", sa.String()),
    )
    op.bulk_insert(
        tags_table,
        [
            {"id": 1, "name": "Seasonal", "slug": "seasonal"},
            {"id": 2, "name": "Classic", "slug": "classic"},
            {"id": 3, "name": "Iced", "slug": "iced"},
            {"id": 4, "name": "Hot", "slug": "hot"},
            {"id": 5, "name": "Fruity", "slug": "fruity"},
            {"id": 6, "name": "Creamy", "slug": "creamy"},
            {"id": 7, "name": "Sweet", "slug": "sweet"},
        ],
    )

    recipes_table = sa.table(
        "curated_recipe",
        sa.column("id", sa.Integer()),
        sa.column("slug", sa.String()),
        sa.column("title", sa.String()),
        sa.column("description", sa.String()),
        sa.column("prep_time_minutes", sa.Integer()),
        sa.column("servings", sa.Integer()),
        sa.column("instructions", sa.Text()),
        sa.column("first_published_at", sa.DateTime()),
    )
    op.bulk_insert(
        recipes_table,
        [
            {
                "id": 1,
                "slug": "spiced-maple-matcha-latte",
                "title": "Spiced Maple Matcha Latte",
                "description": "A cozy, gently sweet latte with maple and warming cinnamon.",
                "prep_time_minutes": 8,
                "servings": 1,
                "instructions": "Sift the matcha into a bowl and whisk with hot water until smooth and lightly frothy.\nWarm the milk with maple syrup and cinnamon.\nPour the matcha into a mug, add the warm milk, and stir gently.",
                "first_published_at": datetime(2025, 12, 1),
            },
            {
                "id": 2,
                "slug": "gingerbread-matcha-latte",
                "title": "Gingerbread Matcha Latte",
                "description": "A winter latte with molasses, ginger, and a soft matcha finish.",
                "prep_time_minutes": 9,
                "servings": 1,
                "instructions": "Whisk the matcha with hot water until no dry clumps remain.\nWarm the milk with molasses, ginger, and cinnamon, stirring until combined.\nPour the spiced milk into the matcha and serve warm.",
                "first_published_at": datetime(2025, 12, 5),
            },
            {
                "id": 3,
                "slug": "cranberry-vanilla-matcha",
                "title": "Cranberry Vanilla Matcha",
                "description": "Bright cranberry and vanilla meet creamy oat milk and smooth matcha.",
                "prep_time_minutes": 8,
                "servings": 1,
                "instructions": "Whisk the matcha with hot water until smooth.\nStir the cranberry syrup and vanilla into the oat milk.\nPour the matcha over the flavored oat milk and serve warm.",
                "first_published_at": datetime(2025, 12, 10),
            },
            {
                "id": 4,
                "slug": "classic-matcha",
                "title": "Classic Matcha",
                "description": "A simple bowl of whisked matcha with a clean, grassy finish.",
                "prep_time_minutes": 4,
                "servings": 1,
                "instructions": "Sift the matcha into a bowl.\nAdd the hot water and whisk briskly in a zigzag motion until a fine foam forms.\nServe immediately.",
                "first_published_at": datetime(2024, 1, 15),
            },
            {
                "id": 5,
                "slug": "iced-matcha-latte",
                "title": "Iced Matcha Latte",
                "description": "A refreshing everyday matcha latte poured over ice.",
                "prep_time_minutes": 5,
                "servings": 1,
                "instructions": "Whisk the matcha with hot water until smooth, then let it cool briefly.\nFill a glass with ice and pour in the oat milk.\nAdd the matcha and stir before drinking.",
                "first_published_at": datetime(2024, 5, 20),
            },
            {
                "id": 6,
                "slug": "honey-matcha-latte",
                "title": "Honey Matcha Latte",
                "description": "A mellow matcha latte lightly sweetened with honey.",
                "prep_time_minutes": 7,
                "servings": 1,
                "instructions": "Whisk the matcha with hot water until smooth.\nWarm the milk and stir in the honey until dissolved.\nPour the honey milk into a cup and add the matcha.",
                "first_published_at": datetime(2024, 8, 12),
            },
        ],
    )

    ingredient_table = sa.table(
        "recipe_ingredient",
        sa.column("id", sa.Integer()),
        sa.column("recipe_id", sa.Integer()),
        sa.column("name", sa.String()),
        sa.column("quantity", sa.Numeric(precision=8, scale=2)),
        sa.column("unit", sa.String()),
        sa.column("position", sa.Integer()),
    )
    ingredient_data = [
        (1, "Dry matcha powder", "2", "g"),
        (1, "Hot water", "60", "mL"),
        (1, "Whole milk", "180", "mL"),
        (1, "Maple syrup", "15", "mL"),
        (1, "Ground cinnamon", "0.5", "tsp"),
        (2, "Dry matcha powder", "2", "g"),
        (2, "Hot water", "60", "mL"),
        (2, "Whole milk", "180", "mL"),
        (2, "Molasses", "5", "mL"),
        (2, "Ground ginger", "0.25", "tsp"),
        (2, "Ground cinnamon", "0.25", "tsp"),
        (3, "Dry matcha powder", "2", "g"),
        (3, "Hot water", "60", "mL"),
        (3, "Oat milk", "180", "mL"),
        (3, "Cranberry syrup", "15", "mL"),
        (3, "Vanilla extract", "1", "mL"),
        (4, "Dry matcha powder", "2", "g"),
        (4, "Hot water", "70", "mL"),
        (5, "Dry matcha powder", "2", "g"),
        (5, "Hot water", "60", "mL"),
        (5, "Oat milk", "180", "mL"),
        (5, "Ice", "1", "cup"),
        (6, "Dry matcha powder", "2", "g"),
        (6, "Hot water", "60", "mL"),
        (6, "Whole milk", "180", "mL"),
        (6, "Honey", "10", "mL"),
    ]
    positions = {}
    ingredient_rows = []
    for index, (recipe_id, name, quantity, unit) in enumerate(ingredient_data, 1):
        positions[recipe_id] = positions.get(recipe_id, 0) + 1
        ingredient_rows.append(
            {
                "id": index,
                "recipe_id": recipe_id,
                "name": name,
                "quantity": Decimal(quantity),
                "unit": unit,
                "position": positions[recipe_id],
            }
        )
    op.bulk_insert(ingredient_table, ingredient_rows)

    recipe_tag_table = sa.table(
        "recipe_tag",
        sa.column("recipe_id", sa.Integer()),
        sa.column("tag_id", sa.Integer()),
    )
    op.bulk_insert(
        recipe_tag_table,
        [
            {"recipe_id": 1, "tag_id": 1},
            {"recipe_id": 1, "tag_id": 4},
            {"recipe_id": 1, "tag_id": 6},
            {"recipe_id": 1, "tag_id": 7},
            {"recipe_id": 2, "tag_id": 1},
            {"recipe_id": 2, "tag_id": 4},
            {"recipe_id": 2, "tag_id": 6},
            {"recipe_id": 2, "tag_id": 7},
            {"recipe_id": 3, "tag_id": 1},
            {"recipe_id": 3, "tag_id": 4},
            {"recipe_id": 3, "tag_id": 5},
            {"recipe_id": 3, "tag_id": 6},
            {"recipe_id": 3, "tag_id": 7},
            {"recipe_id": 4, "tag_id": 2},
            {"recipe_id": 4, "tag_id": 4},
            {"recipe_id": 5, "tag_id": 2},
            {"recipe_id": 5, "tag_id": 3},
            {"recipe_id": 5, "tag_id": 6},
            {"recipe_id": 6, "tag_id": 2},
            {"recipe_id": 6, "tag_id": 4},
            {"recipe_id": 6, "tag_id": 6},
            {"recipe_id": 6, "tag_id": 7},
        ],
    )


def downgrade():
    op.drop_table("recipe_tag")
    op.drop_table("recipe_ingredient")
    op.drop_table("curated_recipe")
    op.drop_table("catalog_tag")
