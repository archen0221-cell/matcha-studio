from matcha_studio import create_app


def test_migrations_initialize_a_fresh_mysql_database():
    app = create_app({"TESTING": True})

    result = app.test_cli_runner().invoke(args=["db", "upgrade"])

    assert result.exit_code == 0, result.output

    with app.app_context():
        from sqlalchemy import inspect

        from matcha_studio import db

        table_names = set(inspect(db.engine).get_table_names())
        assert {
            "member",
            "account_token",
            "favorites_collection",
            "favorites_recipe",
            "recipe_variation",
            "variation_ingredient",
            "admin_bootstrap",
            "community_recipe",
            "community_recipe_ingredient",
            "community_recipe_tag",
            "conversion_ingredient",
            "conversion_ingredient_alias",
            "ingredient_conversion_factor",
        }.issubset(table_names)
        member_columns = {
            column["name"] for column in inspect(db.engine).get_columns("member")
        }
        assert "is_admin" in member_columns
        variation_name = next(
            column
            for column in inspect(db.engine).get_columns("recipe_variation")
            if column["name"] == "name"
        )
        assert variation_name["nullable"]
