import os

from flask import Flask, render_template
from flask import jsonify
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError

db = SQLAlchemy()
migrate = Migrate()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") if not test_config else "test-secret",
        PASSWORD_RESET_LIFETIME_SECONDS=int(os.environ.get("PASSWORD_RESET_LIFETIME_SECONDS", "3600")),
        SMTP_HOST=os.environ.get("SMTP_HOST", ""),
        SMTP_PORT=int(os.environ.get("SMTP_PORT", "587")),
        SMTP_USER=os.environ.get("SMTP_USER", ""),
        SMTP_PASSWORD=os.environ.get("SMTP_PASSWORD", ""),
        SMTP_FROM=os.environ.get("SMTP_FROM", ""),
        SMTP_USE_TLS=os.environ.get("SMTP_USE_TLS", "true").lower() == "true",
        SQLALCHEMY_DATABASE_URI=URL.create(
            "mysql+pymysql",
            username=os.environ.get("DATABASE_USER"),
            password=os.environ.get("DATABASE_PASSWORD"),
            host=os.environ.get("DATABASE_HOST", "db"),
            port=int(os.environ.get("DATABASE_PORT", "3306")),
            database=os.environ.get("DATABASE_NAME"),
        ),
        SQLALCHEMY_ENGINE_OPTIONS={
            "pool_pre_ping": True,
            "connect_args": {"connect_timeout": 2},
        },
    )
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)

    if not app.config.get("TESTING") and not os.environ.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY must be configured")

    from matcha_studio.admin import register_admin_commands
    from matcha_studio.auth import register_auth_routes
    from matcha_studio.catalog import register_catalog_routes
    from matcha_studio.community import register_community_routes
    from matcha_studio.conversions import register_conversion_routes
    from matcha_studio.favorites import register_favorites_routes
    from matcha_studio.variations import register_variation_routes

    register_auth_routes(app)
    register_admin_commands(app)
    register_catalog_routes(app)
    register_community_routes(app)
    register_conversion_routes(app)
    register_favorites_routes(app)
    register_variation_routes(app)

    @app.get("/")
    def home():
        return render_template("index.html")

    @app.get("/health/ready")
    def readiness():
        try:
            with db.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
        except SQLAlchemyError as error:
            app.logger.warning(
                "Database readiness check failed: %s", type(error).__name__
            )
            return jsonify(status="not_ready"), 503

        return jsonify(status="ready")

    return app
