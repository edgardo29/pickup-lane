"""F26 the staff access check Admin Sign In runs after sign-in."""

from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from backend.models import User
from backend.tests.factories import make_user


def access_state(db, user):
    """The account fields the access check reads and must never change."""
    return db.execute(
        select(User.role, User.account_status, User.deleted_at).where(
            User.id == user.id
        )
    ).one()


@pytest.mark.page("F26", 1)
@pytest.mark.page("F26", 2)
def test_an_active_verified_admin_has_staff_access(db, client, firebase):
    admin = make_user(db, role="admin")

    response = client.get("/admin/me", headers=firebase.sign_in(admin))

    assert response.status_code == 200
    body = response.json()
    assert (body["user_id"], body["role"], body["account_status"]) == (
        str(admin.id),
        "admin",
        "active",
    )
    # The check first copies the verified email from Firebase onto the account,
    # which moves the stored update time; the answer reports the stored value.
    db.refresh(admin)
    assert datetime.fromisoformat(body["role_updated_at"]) == admin.updated_at


@pytest.mark.page("F26", 5)
def test_an_active_verified_player_is_denied_staff_access(db, client, firebase):
    player = make_user(db, role="player")
    before = access_state(db, player)

    response = client.get("/admin/me", headers=firebase.sign_in(player))

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required."
    assert access_state(db, player) == before


@pytest.mark.page("F26", 5)
def test_a_suspended_admin_is_denied_staff_access(db, client, firebase):
    admin = make_user(db, role="admin", account_status="suspended")
    before = access_state(db, admin)

    response = client.get("/admin/me", headers=firebase.sign_in(admin))

    assert response.status_code == 403
    assert response.json()["detail"] == "Active account required."
    assert access_state(db, admin) == before


@pytest.mark.page("F26", 5)
def test_an_admin_pending_deletion_is_denied_staff_access(db, client, firebase):
    # Deleting an account first marks it pending deletion; its Firebase sign-in
    # still works until the deletion finishes.
    admin = make_user(db, role="admin", account_status="pending_deletion")
    before = access_state(db, admin)

    response = client.get("/admin/me", headers=firebase.sign_in(admin))

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found."
    assert access_state(db, admin) == before


@pytest.mark.page("F26", 5)
def test_a_deleted_admin_is_denied_staff_access(db, client, firebase):
    admin = make_user(db, role="admin")
    headers = firebase.sign_in(admin)
    # Finishing a deletion removes the Firebase account and clears the
    # account's sign-in link and personal details, as the deletion workflow
    # does; a token issued before then is still presented.
    firebase.accounts.pop(admin.auth_user_id)
    admin.auth_user_id = None
    admin.email = None
    admin.first_name = "Deleted"
    admin.last_name = "User"
    admin.account_status = "deleted"
    admin.deleted_at = datetime.now(UTC)
    db.flush()
    before = access_state(db, admin)

    response = client.get("/admin/me", headers=headers)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired authentication token."
    assert access_state(db, admin) == before


@pytest.mark.page("F26", 5)
def test_an_admin_whose_firebase_account_is_disabled_is_denied_staff_access(
    db, client, firebase
):
    admin = make_user(db, role="admin")
    headers = firebase.sign_in(admin)
    firebase.accounts[admin.auth_user_id].disabled = True
    before = access_state(db, admin)

    response = client.get("/admin/me", headers=headers)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired authentication token."
    assert access_state(db, admin) == before


@pytest.mark.page("F26", 5)
def test_an_admin_with_an_unverified_email_is_denied_staff_access(db, client, firebase):
    admin = make_user(db, role="admin")
    before = access_state(db, admin)

    response = client.get(
        "/admin/me", headers=firebase.sign_in(admin, email_verified=False)
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Verified email required."
    assert access_state(db, admin) == before


@pytest.mark.page("F26", 7)
def test_the_access_check_fails_without_granting_access_when_firebase_is_unreachable(
    db, client, firebase
):
    admin = make_user(db, role="admin")
    headers = firebase.sign_in(admin)
    firebase.unavailable = True
    before = access_state(db, admin)

    response = client.get("/admin/me", headers=headers)

    assert response.status_code == 503
    assert response.json()["detail"] == "Firebase authentication is unavailable."
    assert access_state(db, admin) == before
