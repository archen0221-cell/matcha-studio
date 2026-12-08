import hashlib
import re
import secrets
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from flask import current_app, jsonify, redirect, render_template, request, session, url_for
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from matcha_studio import db


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Member(db.Model):
    __tablename__ = "member"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(254), nullable=False, unique=True)
    display_name = db.Column(db.String(50), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    pending_email = db.Column(db.String(254), nullable=True)
    verified_at = db.Column(db.DateTime, nullable=True)
    is_admin = db.Column(
        db.Boolean, nullable=False, default=False, server_default="0"
    )
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)


class AccountToken(db.Model):
    __tablename__ = "account_token"

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey("member.id", ondelete="CASCADE"), nullable=False)
    purpose = db.Column(db.String(30), nullable=False)
    token_hash = db.Column(db.String(64), nullable=False, unique=True)
    target_value = db.Column(db.String(254), nullable=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    used_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)

    member = db.relationship("Member")


def _hash_token(raw_token):
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _create_token(member, purpose, target_value=None, lifetime_hours=24, lifetime_seconds=None):
    raw_token = secrets.token_urlsafe(32)
    expires_at = _utcnow() + timedelta(hours=lifetime_hours)
    if lifetime_seconds is not None:
        expires_at = _utcnow() + timedelta(seconds=lifetime_seconds)
        if lifetime_seconds <= 0:
            expires_at = _utcnow() - timedelta(seconds=1)
    token = AccountToken(
        member_id=member.id,
        purpose=purpose,
        token_hash=_hash_token(raw_token),
        target_value=target_value,
        expires_at=expires_at,
    )
    db.session.add(token)
    db.session.commit()
    return raw_token


def _current_member():
    member_id = session.get("member_id")
    if member_id is None:
        return None
    return db.session.get(Member, member_id)


def _send_account_email(app, recipient, subject, body):
    if app.config.get("TESTING"):
        return

    host = app.config.get("SMTP_HOST")
    if not host:
        app.logger.warning("Email delivery skipped because SMTP_HOST is not configured")
        return

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = app.config["SMTP_FROM"]
    message["To"] = recipient
    message.set_content(body)

    port = int(app.config.get("SMTP_PORT", 587))
    with smtplib.SMTP(host, port, timeout=10) as smtp:
        if app.config.get("SMTP_USE_TLS"):
            smtp.starttls()
        username = app.config.get("SMTP_USER")
        password = app.config.get("SMTP_PASSWORD")
        if username:
            smtp.login(username, password)
        smtp.send_message(message)


def _member_only():
    member = _current_member()
    if member is None:
        return None, jsonify(status="login_required"), 401
    if member.verified_at is None and not current_app.debug:
        return None, jsonify(status="email_verification_required"), 403
    return member, None, None


def register_auth_routes(app):
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "GET":
            return render_template("auth/register.html")

        email = request.form.get("email", "").strip().lower()
        display_name = request.form.get("display_name", "").strip()
        password = request.form.get("password", "")

        if not EMAIL_PATTERN.match(email):
            return jsonify(status="invalid", field="email", message="Enter a valid email address."), 400
        if not (2 <= len(display_name) <= 50):
            return jsonify(status="invalid", field="display_name", message="Display name must be 2 to 50 characters."), 400
        if len(password) < 10:
            return jsonify(status="invalid", field="password", message="Password must be at least 10 characters."), 400

        existing = db.session.scalar(
            db.select(Member).where(or_(Member.email == email, Member.display_name == display_name))
        )
        if existing is not None:
            field = "email" if existing.email.lower() == email else "display_name"
            message = "Email address is already registered." if field == "email" else "Display name is already registered."
            return jsonify(status="duplicate", field=field, message=message), 409

        if (
            not app.config.get("TESTING")
            and not app.debug
            and not app.config.get("SMTP_HOST")
        ):
            return render_template(
                "auth/register.html",
                registration_message=(
                    "Email verification is not configured. Please contact the "
                    "site administrator before creating an account."
                ),
            ), 503

        member = Member(
            email=email,
            display_name=display_name,
            password_hash=generate_password_hash(password),
        )
        db.session.add(member)
        db.session.flush()
        from matcha_studio.favorites import FavoritesCollection

        db.session.add(FavoritesCollection(member_id=member.id))
        local_debug_bypass = app.debug and not app.config.get("TESTING")
        try:
            if local_debug_bypass:
                db.session.commit()
                verification_url = None
            else:
                raw_token = _create_token(
                    member, "email_verification", target_value=email
                )
                verification_url = url_for(
                    "verify_email",
                    raw_token=raw_token,
                    _external=not app.config.get("TESTING"),
                )
        except IntegrityError:
            db.session.rollback()
            return jsonify(status="duplicate", field="account", message="Email address or display name is already registered."), 409
        if verification_url is not None:
            _send_account_email(
                app,
                email,
                "Verify your Matcha Studio email",
                f"Verify your email:\n{verification_url}",
            )

        payload = {"status": "verification_required"}
        if local_debug_bypass:
            return render_template(
                "auth/register.html",
                registration_message=(
                    "Email verification is skipped in local debug mode. "
                    "You can sign in now."
                ),
            ), 201
        if app.config.get("TESTING"):
            payload["verification_url"] = verification_url
            return jsonify(payload), 201
        return render_template(
            "auth/register.html",
            registration_message="Account created. Check your email to verify it.",
        ), 201

    @app.get("/verify-email/<raw_token>")
    def verify_email(raw_token):
        token = db.session.scalar(
            db.select(AccountToken).where(
                AccountToken.purpose == "email_verification",
                AccountToken.token_hash == _hash_token(raw_token),
                AccountToken.used_at.is_(None),
                AccountToken.expires_at > _utcnow(),
            )
        )
        if token is None:
            return jsonify(status="invalid_or_expired"), 400

        member = db.session.get(Member, token.member_id)
        target_email = token.target_value or member.email
        if member.pending_email is not None and target_email != member.pending_email:
            token.used_at = _utcnow()
            db.session.commit()
            return jsonify(status="invalid_or_superseded"), 400

        if db.session.scalar(db.select(Member).where(Member.email == target_email, Member.id != member.id)):
            token.used_at = _utcnow()
            db.session.commit()
            return jsonify(status="email_unavailable"), 409

        member.email = target_email
        member.pending_email = None
        member.verified_at = _utcnow()
        token.used_at = _utcnow()
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify(status="email_unavailable"), 409
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            return render_template("auth/login.html")

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        member = db.session.scalar(db.select(Member).where(Member.email == email))
        if member is None or not check_password_hash(member.password_hash, password):
            return jsonify(status="invalid_credentials", message="Email or password is incorrect."), 401
        if member.verified_at is None and not app.debug:
            return jsonify(status="email_verification_required", message="Verify your email before signing in."), 403

        session.clear()
        session["member_id"] = member.id
        return redirect(url_for("account"))

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("home"))

    @app.route("/account", methods=["GET"])
    def account():
        member, error, status = _member_only()
        if error is not None:
            return error, status
        return render_template("auth/account.html", member=member)

    @app.post("/account/display-name")
    def update_display_name():
        member, error, status = _member_only()
        if error is not None:
            return error, status

        display_name = request.form.get("display_name", "").strip()
        if not (2 <= len(display_name) <= 50):
            return jsonify(status="invalid", field="display_name", message="Display name must be 2 to 50 characters."), 400

        existing = db.session.scalar(
            db.select(Member).where(
                db.func.lower(Member.display_name) == display_name.lower(),
                Member.id != member.id,
            )
        )
        if existing is not None:
            return jsonify(status="duplicate", field="display_name", message="Display name is already registered."), 409

        member.display_name = display_name
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify(status="duplicate", field="display_name", message="Display name is already registered."), 409
        return jsonify(status="updated", display_name=member.display_name), 200

    @app.post("/account/email")
    def update_email():
        member, error, status = _member_only()
        if error is not None:
            return error, status

        email = request.form.get("email", "").strip().lower()
        if not EMAIL_PATTERN.match(email):
            return jsonify(status="invalid", field="email", message="Enter a valid email address."), 400

        existing = db.session.scalar(
            db.select(Member).where(
                db.func.lower(Member.email) == email,
                Member.id != member.id,
            )
        )
        if existing is not None:
            return jsonify(status="duplicate", field="email", message="Email address is already registered."), 409

        member.pending_email = email
        db.session.execute(
            db.update(AccountToken).where(
                AccountToken.member_id == member.id,
                AccountToken.purpose == "email_verification",
                AccountToken.used_at.is_(None),
            ).values(used_at=_utcnow())
        )
        db.session.flush()
        raw_token = _create_token(member, "email_verification", target_value=email)
        verification_url = url_for("verify_email", raw_token=raw_token, _external=not app.config.get("TESTING"))
        _send_account_email(app, email, "Verify your new Matcha Studio email", f"Verify this email change:\n{verification_url}")
        payload = {"status": "verification_pending", "pending_email": email}
        if app.config.get("TESTING"):
            payload["verification_url"] = verification_url
        return jsonify(payload), 200

    @app.post("/account/password")
    def update_password():
        member, error, status = _member_only()
        if error is not None:
            return error, status

        current_password = request.form.get("current_password", "")
        new_password = request.form.get("password", "")
        if not check_password_hash(member.password_hash, current_password):
            return jsonify(status="invalid", field="current_password", message="Current password is incorrect."), 401
        if len(new_password) < 10:
            return jsonify(status="invalid", field="password", message="Password must be at least 10 characters."), 400

        member.password_hash = generate_password_hash(new_password)
        db.session.commit()
        return jsonify(status="updated"), 200

    @app.route("/password-reset/request", methods=["GET", "POST"])
    def password_reset_request():
        if request.method == "GET":
            return render_template("auth/password_reset_request.html")

        email = request.form.get("email", "").strip().lower()
        member = db.session.scalar(db.select(Member).where(Member.email == email))
        payload = {
            "status": "if_registered",
            "message": "If an account exists, a password-reset link will be sent.",
        }
        if member is not None and member.verified_at is not None:
            lifetime_seconds = app.config["PASSWORD_RESET_LIFETIME_SECONDS"]
            raw_token = _create_token(
                member,
                "password_reset",
                lifetime_seconds=lifetime_seconds,
            )
            reset_url = url_for(
                "password_reset",
                raw_token=raw_token,
                _external=not app.config.get("TESTING"),
            )
            _send_account_email(
                app,
                member.email,
                "Reset your Matcha Studio password",
                f"Use this link to reset your password:\n{reset_url}",
            )
            if app.config.get("TESTING"):
                payload["reset_url"] = reset_url
        return jsonify(payload), 200

    @app.route("/password-reset/<raw_token>", methods=["GET", "POST"])
    def password_reset(raw_token):
        token = db.session.scalar(
            db.select(AccountToken).where(
                AccountToken.purpose == "password_reset",
                AccountToken.token_hash == _hash_token(raw_token),
                AccountToken.used_at.is_(None),
                AccountToken.expires_at > _utcnow(),
            )
        )
        if token is None:
            return jsonify(status="invalid_or_expired"), 400

        if request.method == "GET":
            return render_template("auth/password_reset.html")

        password = request.form.get("password", "")
        if len(password) < 10:
            return jsonify(status="invalid", field="password", message="Password must be at least 10 characters."), 400

        member = db.session.get(Member, token.member_id)
        result = db.session.execute(
            db.update(AccountToken).where(
                AccountToken.id == token.id,
                AccountToken.used_at.is_(None),
                AccountToken.expires_at > _utcnow(),
            ).values(used_at=_utcnow())
        )
        if result.rowcount != 1:
            db.session.rollback()
            return jsonify(status="invalid_or_expired"), 400

        member.password_hash = generate_password_hash(password)
        db.session.commit()

        session.clear()
        session["member_id"] = member.id
        return redirect(url_for("account"))
