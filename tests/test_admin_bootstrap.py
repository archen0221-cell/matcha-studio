from datetime import datetime, timezone

from matcha_studio import db
from matcha_studio.auth import Member


def _create_verified_member(client, email="first-admin@example.com"):
    with client.application.app_context():
        member = Member(
            email=email,
            display_name="FirstAdmin",
            password_hash="already-hashed",
            verified_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )
        db.session.add(member)
        db.session.commit()
        return member.id


def test_bootstrap_designates_one_existing_verified_member_as_first_admin(client):
    member_id = _create_verified_member(client)
    runner = client.application.test_cli_runner()

    result = runner.invoke(
        args=["admin", "bootstrap", "first-admin@example.com"]
    )

    assert result.exit_code == 0, result.output
    with client.application.app_context():
        member = db.session.get(Member, member_id)
        assert member.is_admin is True

    repeated = runner.invoke(
        args=["admin", "bootstrap", "first-admin@example.com"]
    )
    assert repeated.exit_code != 0
    assert "already been used" in repeated.output.lower()

    with client.application.app_context():
        member = db.session.get(Member, member_id)
        member.is_admin = False
        db.session.commit()
    used = runner.invoke(
        args=["admin", "bootstrap", "first-admin@example.com"]
    )
    assert used.exit_code != 0
    assert "already been used" in used.output.lower()


def test_bootstrap_rejects_an_unverified_member(client):
    with client.application.app_context():
        db.session.add(
            Member(
                email="unverified@example.com",
                display_name="Unverified",
                password_hash="already-hashed",
            )
        )
        db.session.commit()

    result = client.application.test_cli_runner().invoke(
        args=["admin", "bootstrap", "unverified@example.com"]
    )

    assert result.exit_code != 0
    assert "verify" in result.output.lower()
