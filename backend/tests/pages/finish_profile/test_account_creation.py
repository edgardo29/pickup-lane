"""F06 account synchronization and ownership use real PostgreSQL workflows."""

import pytest
from sqlalchemy import select

from backend.models import User, UserSettings, UserStats
from backend.tests.factories import make_user
from backend.tests.pages.finish_profile.conftest import accounts, identity


@pytest.mark.page("F06", 1, 2)
def test_a_new_identity_gains_one_account_with_its_context(db, client, firebase):
    response = client.post("/auth/sync-user", headers=identity(firebase))
    assert response.status_code == 200
    user = db.scalar(select(User))
    assert user.auth_user_id == "synthetic-f06-identity"
    assert response.json()["id"] == str(user.id)
    assert (user.first_name, user.last_name, user.date_of_birth) == (None, None, None)
    settings = db.get(UserSettings, user.id)
    stats = db.get(UserStats, user.id)
    assert settings is not None and not settings.marketing_opt_in
    assert stats is not None and stats.games_played_count == 0
    assert len(list(db.scalars(select(User)))) == 1


@pytest.mark.page("F06", 1, 2, 9)
def test_sync_reuses_the_account_and_context(db, client, firebase):
    headers = identity(firebase)
    first = client.post("/auth/sync-user", headers=headers)
    assert first.status_code == 200
    before = accounts(db)
    again = client.post("/auth/sync-user", headers=headers)
    assert again.status_code == 200
    assert again.json()["id"] == first.json()["id"]
    assert accounts(db) == before


@pytest.mark.page("F06", 1, 2, 10)
@pytest.mark.parametrize("role", ["player", "admin"])
def test_profile_details_save_only_to_the_authenticated_account(
    db, client, firebase, role
):
    other = make_user(db)
    before = (other.first_name, other.last_name, other.date_of_birth)
    user = make_user(db, first_name=None, last_name=None, role=role)
    response = client.patch(
        "/users/me",
        headers=firebase.sign_in(user),
        json={
            "first_name": "Jordan",
            "last_name": "Player",
            "date_of_birth": "1990-01-01",
        },
    )
    assert response.status_code == 200
    assert response.json()["id"] == str(user.id)
    db.expire_all()
    assert (user.first_name, user.last_name, user.date_of_birth.isoformat()) == (
        "Jordan",
        "Player",
        "1990-01-01",
    )
    assert (other.first_name, other.last_name, other.date_of_birth) == before


@pytest.mark.page("F06", 7)
@pytest.mark.parametrize(
    "method,path,body",
    [
        ("post", "/auth/sync-user", None),
        ("patch", "/users/me", {"first_name": "Jordan"}),
        ("delete", "/auth/unfinished-account", None),
    ],
)
def test_account_changes_require_authentication(
    db, client, firebase, method, path, body
):
    user = make_user(db, first_name=None, last_name=None)
    firebase.sign_in(user)
    before = accounts(db)
    response = getattr(client, method)(path, **({"json": body} if body else {}))
    assert response.status_code == 401
    assert accounts(db) == before


@pytest.mark.page("F06", 8)
def test_sync_cannot_claim_another_identitys_account(db, client, firebase):
    user = make_user(db)
    before = accounts(db)
    response = client.post(
        "/auth/sync-user", headers=identity(firebase, email=user.email)
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "A user with this email already exists."
    assert accounts(db) == before
