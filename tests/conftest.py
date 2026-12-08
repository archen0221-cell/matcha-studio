import pytest

from matcha_studio import create_app, db
from matcha_studio.admin import AdminBootstrap
from matcha_studio.auth import AccountToken, Member
from matcha_studio.conversions import (
    ConversionIngredient,
    IngredientAlias,
    IngredientConversionFactor,
)


def _reset_conversion_references():
    db.session.query(IngredientConversionFactor).delete()
    db.session.query(IngredientAlias).delete()
    db.session.query(ConversionIngredient).filter(
        ConversionIngredient.name != "Water"
    ).delete()
    water = db.session.scalar(
        db.select(ConversionIngredient).where(
            ConversionIngredient.name == "Water"
        )
    )
    if water is not None:
        db.session.add(IngredientAlias(alias="Hot water", ingredient=water))


@pytest.fixture
def client():
    app = create_app({"TESTING": True})
    with app.app_context():
        _reset_conversion_references()
        db.session.query(AdminBootstrap).delete()
        db.session.query(AccountToken).delete()
        db.session.query(Member).delete()
        db.session.commit()
    with app.app_context():
        yield app.test_client()
        _reset_conversion_references()
        db.session.query(AdminBootstrap).delete()
        db.session.query(AccountToken).delete()
        db.session.query(Member).delete()
        db.session.commit()
