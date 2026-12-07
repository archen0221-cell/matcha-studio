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
