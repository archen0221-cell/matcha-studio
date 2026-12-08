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
        }.issubset(table_names)
