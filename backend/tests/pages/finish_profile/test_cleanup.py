"""F06 abandonment removes only an unfinished account, and fails recoverably."""

from datetime import date

import pytest
from sqlalchemy import select

from backend.models import User, UserSettings, UserStats
from backend.tests.factories import make_user
from backend.tests.pages.finish_profile.conftest import accounts, identity


@pytest.mark.page("F06", 4)
@pytest.mark.parametrize("has_profile", [False, True])
def test_cleanup_removes_the_unfinished_identity_and_context(
    db, client, firebase, has_profile
):
    headers = identity(firebase)
    if has_profile:
        assert client.post("/auth/sync-user", headers=headers).status_code == 200
    response = client.delete("/auth/unfinished-account", headers=headers)
    assert response.status_code == 204
    assert response.content == b""
    db.expire_all()
    assert all(
        list(db.scalars(select(model))) == []
        for model in (User, UserSettings, UserStats)
    )
    assert "synthetic-f06-identity" not in firebase.accounts


@pytest.mark.page("F06", 8)
def test_failed_cleanup_preserves_the_unfinished_records(
    db, client, firebase, monkeypatch
):
    headers = identity(firebase)
    assert client.post("/auth/sync-user", headers=headers).status_code == 200
    before = accounts(db)

    def fail(uid):
        raise RuntimeError("Synthetic Firebase cleanup failure")

    monkeypatch.setattr(
        "backend.services.auth_account_service.delete_firebase_user", fail
    )
    response = client.delete("/auth/unfinished-account", headers=headers)
    assert response.status_code == 502
    assert (
        response.json()["detail"]
        == "Firebase could not clean up this sign-up. Please try again."
    )
    db.expire_all()
    assert accounts(db) == before
    assert "synthetic-f06-identity" in firebase.accounts


@pytest.mark.page("F06", 4)
def test_cleanup_cannot_remove_a_completed_account(db, client, firebase):
    user = make_user(db, date_of_birth=date(1990, 1, 1))
    headers = firebase.sign_in(user)
    before = accounts(db)
    response = client.delete("/auth/unfinished-account", headers=headers)
    assert response.status_code == 409
    assert response.json()["detail"] == "Completed accounts must use account deletion."
    assert accounts(db) == before
    assert user.auth_user_id in firebase.accounts
