def test_visitor_can_register_verify_and_sign_in(client):
    registration = client.post(
        "/register",
        data={
            "email": "member@example.com",
            "display_name": "MatchaMember",
            "password": "StrongPass!123",
        },
    )

    assert registration.status_code == 201
    verification_url = registration.get_json()["verification_url"]

    assert client.post(
        "/login",
        data={"email": "member@example.com", "password": "StrongPass!123"},
        follow_redirects=False,
    ).status_code == 403

    verification = client.get(verification_url)
    assert verification.status_code in (302, 200)

    login = client.post(
        "/login",
        data={"email": "member@example.com", "password": "StrongPass!123"},
        follow_redirects=False,
    )
    assert login.status_code == 302
    assert login.headers["Location"].endswith("/account")

    with client.application.app_context():
        from werkzeug.security import check_password_hash

        from matcha_studio.auth import Member
        from matcha_studio import db

        member = db.session.scalar(db.select(Member).where(Member.email == "member@example.com"))
        assert member.password_hash != "StrongPass!123"
        assert check_password_hash(member.password_hash, "StrongPass!123")


def test_local_debug_registration_skips_email_verification(client):
    client.application.config.update(
        DEBUG=True,
        TESTING=False,
        SMTP_HOST="",
    )

    registration = client.post(
        "/register",
        data={
            "email": "local-dev@example.com",
            "display_name": "LocalDevMember",
            "password": "StrongPass!123",
        },
    )

    assert registration.status_code == 201
    assert b"Email verification is skipped" in registration.data
    assert b"Verify email address" not in registration.data

    login = client.post(
        "/login",
        data={
            "email": "local-dev@example.com",
            "password": "StrongPass!123",
        },
    )
    assert login.status_code == 302
    assert login.headers["Location"].endswith("/account")
    assert client.get("/account").status_code == 200


def test_local_debug_allows_existing_unverified_member_to_sign_in(client):
    registration = client.post(
        "/register",
        data={
            "email": "existing-unverified@example.com",
            "display_name": "ExistingUnverifiedMember",
            "password": "StrongPass!123",
        },
    )
    assert registration.status_code == 201
    assert registration.get_json()["status"] == "verification_required"

    client.application.config["DEBUG"] = True
    login = client.post(
        "/login",
        data={
            "email": "existing-unverified@example.com",
            "password": "StrongPass!123",
        },
    )

    assert login.status_code == 302
    assert login.headers["Location"].endswith("/account")
    assert client.get("/account").status_code == 200


def test_registration_without_smtp_fails_clearly_outside_debug_mode(client):
    client.application.config.update(
        DEBUG=False,
        TESTING=False,
        SMTP_HOST="",
    )

    registration = client.post(
        "/register",
        data={
            "email": "no-smtp@example.com",
            "display_name": "NoSmtpMember",
            "password": "StrongPass!123",
        },
    )

    assert registration.status_code == 503
    assert b"Email verification is not configured" in registration.data
    assert b"Verify email address" not in registration.data

    with client.application.app_context():
        from matcha_studio import db
        from matcha_studio.auth import Member

        member = db.session.scalar(
            db.select(Member).where(Member.email == "no-smtp@example.com")
        )
        assert member is None


def test_password_reset_link_recovers_access_and_cannot_be_reused(client):
    registration = client.post(
        "/register",
        data={
            "email": "reset@example.com",
            "display_name": "ResetMember",
            "password": "OldPassword!123",
        },
    )
    client.get(registration.get_json()["verification_url"])

    request_reset = client.post(
        "/password-reset/request",
        data={"email": "reset@example.com"},
    )
    assert request_reset.status_code == 200
    reset_url = request_reset.get_json()["reset_url"]

    recovery = client.post(
        reset_url,
        data={"password": "NewPassword!123"},
    )
    assert recovery.status_code == 302

    assert client.post(
        "/login",
        data={"email": "reset@example.com", "password": "OldPassword!123"},
    ).status_code == 401
    assert client.post(
        "/login",
        data={"email": "reset@example.com", "password": "NewPassword!123"},
    ).status_code == 302

    assert client.post(
        reset_url,
        data={"password": "AnotherPassword!123"},
    ).status_code == 400


def test_duplicate_email_and_display_name_are_rejected(client):
    first = client.post(
        "/register",
        data={
            "email": "unique@example.com",
            "display_name": "UniqueMember",
            "password": "StrongPass!123",
        },
    )
    assert first.status_code == 201

    duplicate_email = client.post(
        "/register",
        data={
            "email": "unique@example.com",
            "display_name": "OtherMember",
            "password": "StrongPass!123",
        },
    )
    assert duplicate_email.status_code == 409
    assert duplicate_email.get_json()["field"] == "email"

    duplicate_name = client.post(
        "/register",
        data={
            "email": "other@example.com",
            "display_name": "UniqueMember",
            "password": "StrongPass!123",
        },
    )
    assert duplicate_name.status_code == 409
    assert duplicate_name.get_json()["field"] == "display_name"


def test_member_can_update_profile_password_and_pending_email(client):
    registration = client.post(
        "/register",
        data={
            "email": "profile@example.com",
            "display_name": "OriginalName",
            "password": "OriginalPass!123",
        },
    )
    client.get(registration.get_json()["verification_url"])
    client.post(
        "/login",
        data={"email": "profile@example.com", "password": "OriginalPass!123"},
    )

    display_name = client.post(
        "/account/display-name",
        data={"display_name": "UpdatedName"},
    )
    assert display_name.status_code == 200

    email_change = client.post(
        "/account/email",
        data={"email": "pending@example.com"},
    )
    assert email_change.status_code == 200
    assert client.get(email_change.get_json()["verification_url"]).status_code == 302

    old_reset = client.post(
        "/password-reset/request",
        data={"email": "profile@example.com"},
    )
    new_reset = client.post(
        "/password-reset/request",
        data={"email": "pending@example.com"},
    )
    assert old_reset.status_code == 200
    assert "reset_url" not in old_reset.get_json()
    assert "reset_url" in new_reset.get_json()

    password_change = client.post(
        "/account/password",
        data={
            "current_password": "OriginalPass!123",
            "password": "UpdatedPass!123",
        },
    )
    assert password_change.status_code == 200

    client.post("/logout")
    assert client.post(
        "/login",
        data={"email": "profile@example.com", "password": "OriginalPass!123"},
    ).status_code == 401
    assert client.post(
        "/login",
        data={"email": "profile@example.com", "password": "UpdatedPass!123"},
    ).status_code == 401
    assert client.post(
        "/login",
        data={"email": "pending@example.com", "password": "UpdatedPass!123"},
    ).status_code == 302


def test_guest_and_unverified_member_cannot_access_account(client):
    assert client.get("/account").status_code == 401

    registration = client.post(
        "/register",
        data={
            "email": "unverified@example.com",
            "display_name": "UnverifiedMember",
            "password": "StrongPass!123",
        },
    )
    assert registration.status_code == 201
    assert client.post(
        "/login",
        data={"email": "unverified@example.com", "password": "StrongPass!123"},
    ).status_code == 403
    assert client.get("/account").status_code == 401
    assert client.post(
        "/account/display-name",
        data={"display_name": "UnauthorizedName"},
    ).status_code == 401


def test_member_cannot_access_or_modify_another_members_account(client):
    first = client.post(
        "/register",
        data={
            "email": "first-member@example.com",
            "display_name": "FirstMember",
            "password": "StrongPass!123",
        },
    )
    client.get(first.get_json()["verification_url"])
    client.post(
        "/login",
        data={"email": "first-member@example.com", "password": "StrongPass!123"},
    )

    second = client.post(
        "/register",
        data={
            "email": "second-member@example.com",
            "display_name": "SecondMember",
            "password": "StrongPass!123",
        },
    )
    client.get(second.get_json()["verification_url"])

    assert client.get("/account/2").status_code == 404
    assert client.post(
        "/members/2/account/display-name",
        data={"display_name": "UnauthorizedName"},
    ).status_code == 404
    assert client.post(
        "/account/display-name",
        data={"display_name": "FirstMemberUpdated"},
    ).status_code == 200


def test_account_page_exposes_profile_update_controls(client):
    registration = client.post(
        "/register",
        data={
            "email": "forms@example.com",
            "display_name": "FormsMember",
            "password": "StrongPass!123",
        },
    )
    client.get(registration.get_json()["verification_url"])
    client.post(
        "/login",
        data={"email": "forms@example.com", "password": "StrongPass!123"},
    )

    account = client.get("/account")

    assert account.status_code == 200
    assert b"/account/display-name" in account.data
    assert b"/account/email" in account.data
    assert b"/account/password" in account.data


def test_password_reset_link_expires(client):
    registration = client.post(
        "/register",
        data={
            "email": "expiry@example.com",
            "display_name": "ExpiryMember",
            "password": "StrongPass!123",
        },
    )
    client.get(registration.get_json()["verification_url"])
    client.application.config["PASSWORD_RESET_LIFETIME_SECONDS"] = 0

    request_reset = client.post(
        "/password-reset/request",
        data={"email": "expiry@example.com"},
    )
    reset_url = request_reset.get_json()["reset_url"]

    assert client.post(
        reset_url,
        data={"password": "NewPassword!123"},
    ).status_code == 400


def test_registration_form_is_available_to_guests(client):
    response = client.get("/register")

    assert response.status_code == 200
    assert b"Create your account" in response.data
    assert b'<link rel="stylesheet" href="/static/style.css">' in response.data
    _assert_home_brand_link(response)


def test_login_form_loads_application_stylesheet(client):
    response = client.get("/login")

    assert response.status_code == 200
    assert b"Sign in" in response.data
    assert b'<link rel="stylesheet" href="/static/style.css">' in response.data
    _assert_home_brand_link(response)


def _assert_home_brand_link(response):
    assert b'<a class="brand" href="/" aria-label="Matcha Studio home">' in response.data


def _register_and_sign_in_member(client, email, display_name):
    registration = client.post(
        "/register",
        data={
            "email": email,
            "display_name": display_name,
            "password": "StrongPass!123",
        },
    )
    assert registration.status_code == 201
    client.get(registration.get_json()["verification_url"])

    login = client.post(
        "/login",
        data={"email": email, "password": "StrongPass!123"},
    )
    assert login.status_code == 302


def test_account_page_has_home_brand_link(client):
    _register_and_sign_in_member(
        client,
        "home-link-account@example.com",
        "HomeLinkAccount",
    )

    response = client.get("/account")

    assert response.status_code == 200
    _assert_home_brand_link(response)


def test_password_reset_request_page_has_home_brand_link(client):
    response = client.get("/password-reset/request")

    assert response.status_code == 200
    _assert_home_brand_link(response)


def test_password_reset_form_has_home_brand_link(client):
    _register_and_sign_in_member(
        client,
        "home-link-reset@example.com",
        "HomeLinkReset",
    )
    request_reset = client.post(
        "/password-reset/request",
        data={"email": "home-link-reset@example.com"},
    )
    reset_url = request_reset.get_json()["reset_url"]

    response = client.get(reset_url)

    assert response.status_code == 200
    _assert_home_brand_link(response)


def test_old_pending_email_verification_cannot_replace_latest_pending_email(client):
    registration = client.post(
        "/register",
        data={
            "email": "owner@example.com",
            "display_name": "OwnerMember",
            "password": "StrongPass!123",
        },
    )
    client.get(registration.get_json()["verification_url"])
    client.post(
        "/login",
        data={"email": "owner@example.com", "password": "StrongPass!123"},
    )

    first_change = client.post(
        "/account/email",
        data={"email": "first@example.com"},
    )
    first_url = first_change.get_json()["verification_url"]

    second_change = client.post(
        "/account/email",
        data={"email": "second@example.com"},
    )
    second_url = second_change.get_json()["verification_url"]

    assert client.get(first_url).status_code == 400

    assert client.get(second_url).status_code == 302
    client.post("/logout")
    assert client.post(
        "/login",
        data={"email": "second@example.com", "password": "StrongPass!123"},
    ).status_code == 302
