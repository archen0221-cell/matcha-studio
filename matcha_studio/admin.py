import click
from flask import abort
from sqlalchemy.exc import IntegrityError

from matcha_studio import db
from matcha_studio.auth import Member, _member_only, _utcnow


class AdminBootstrap(db.Model):
    __tablename__ = "admin_bootstrap"

    id = db.Column(db.Integer, primary_key=True)
    completed_at = db.Column(db.DateTime, nullable=False, default=_utcnow)


def register_admin_commands(app):
    @app.cli.group("admin")
    def admin_commands():
        """Manage the initial application Admin."""

    @admin_commands.command("bootstrap")
    @click.argument("email")
    def bootstrap_admin(email):
        if db.session.get(AdminBootstrap, 1) is not None:
            raise click.ClickException("Admin bootstrap has already been used.")
        if db.session.scalar(
            db.select(Member.id).where(Member.is_admin.is_(True))
        ) is not None:
            raise click.ClickException("An Admin already exists.")

        member = db.session.scalar(
            db.select(Member).where(Member.email == email.strip().lower())
        )
        if member is None:
            raise click.ClickException("No member account matches that email.")
        if member.verified_at is None:
            raise click.ClickException(
                "The member must verify their email before becoming an Admin."
            )

        db.session.add(AdminBootstrap(id=1))
        member.is_admin = True
        try:
            db.session.commit()
        except IntegrityError as error:
            db.session.rollback()
            raise click.ClickException(
                "Admin bootstrap has already been used."
            ) from error
        click.echo(f"Bootstrapped {member.email} as the first Admin.")


def require_admin():
    member, error, status = _member_only()
    if error is not None:
        abort(status)
    if not member.is_admin:
        abort(403)
    return member
