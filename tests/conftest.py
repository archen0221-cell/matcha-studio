import pytest

from matcha_studio import create_app, db
from matcha_studio.admin import AdminBootstrap
from matcha_studio.auth import AccountToken, Member


@pytest.fixture
def client():
    app = create_app({"TESTING": True})
    with app.app_context():
        db.session.query(AdminBootstrap).delete()
        db.session.query(AccountToken).delete()
        db.session.query(Member).delete()
        db.session.commit()
    with app.app_context():
        yield app.test_client()
        db.session.query(AdminBootstrap).delete()
        db.session.query(AccountToken).delete()
        db.session.query(Member).delete()
        db.session.commit()
