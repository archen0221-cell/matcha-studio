from matcha_studio import create_app


def test_migrations_initialize_a_fresh_mysql_database():
    app = create_app({"TESTING": True})

    result = app.test_cli_runner().invoke(args=["db", "upgrade"])

    assert result.exit_code == 0, result.output
