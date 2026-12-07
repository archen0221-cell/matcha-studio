from matcha_studio import create_app


def test_database_readiness_reports_ready_when_mysql_is_available():
    client = create_app({"TESTING": True}).test_client()

    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ready"}


def test_database_readiness_reports_unavailable_without_connection_details():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "mysql+pymysql://127.0.0.1:1/unavailable",
        }
    )
    response = app.test_client().get("/health/ready")

    assert response.status_code == 503
    assert response.get_json() == {"status": "not_ready"}
    assert b"127.0.0.1" not in response.data
