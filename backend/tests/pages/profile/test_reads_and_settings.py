"""F12 reads and preference changes are scoped to the authenticated player."""

import pytest
from sqlalchemy import select

from backend.models import UserSettings, UserStats
from backend.tests.factories import make_game_credit
from backend.tests.pages.profile.conftest import player, save, snapshot


@pytest.mark.page("F12", 1)
@pytest.mark.parametrize("role", ["player", "admin"])
@pytest.mark.parametrize("status", ["active", "suspended"])
def test_profile_read_is_the_authenticated_account(db, client, firebase, role, status):
    user = player(db, role=role, account_status=status)
    other = player(db, first_name="Other")
    response = client.get("/users/me", headers=firebase.sign_in(user))
    assert response.status_code == 200
    assert response.json()["id"] == str(user.id)
    assert response.json()["first_name"] == "Jordan"
    assert other.email not in response.text
    assert "auth_user_id" not in response.json()


@pytest.mark.page("F12", 1)
def test_settings_read_is_the_authenticated_account(db, client, firebase):
    user, other = player(db), player(db)
    save(
        db,
        UserSettings(
            user_id=user.id, email_notifications_enabled=True, selected_city="Chicago"
        ),
    )
    save(db, UserSettings(user_id=other.id, selected_city="Other City"))
    response = client.get("/user-settings/me", headers=firebase.sign_in(user))
    assert response.status_code == 200
    assert response.json()["user_id"] == str(user.id)
    assert response.json()["selected_city"] == "Chicago"
    assert response.json()["email_notifications_enabled"] is True


@pytest.mark.page("F12", 1)
def test_stats_read_is_the_authenticated_account(db, client, firebase):
    user, other = player(db), player(db)
    save(
        db,
        UserStats(
            user_id=user.id, games_played_count=12, games_hosted_completed_count=3
        ),
    )
    save(db, UserStats(user_id=other.id, games_played_count=90))
    response = client.get("/user-stats/me", headers=firebase.sign_in(user))
    assert response.status_code == 200
    assert response.json()["user_id"] == str(user.id)
    assert response.json()["games_played_count"] == 12
    assert response.json()["games_hosted_completed_count"] == 3


@pytest.mark.page("F12", 1)
def test_credit_balance_cannot_read_another_players_credit(db, client, firebase):
    user, other = player(db), player(db)
    make_game_credit(db, user=user, amount_cents=1750)
    make_game_credit(db, user=other, amount_cents=9900)
    headers = firebase.sign_in(user)
    response = client.get("/game-credits/balance", headers=headers)
    assert response.status_code == 200
    assert response.json() == {
        "user_id": str(user.id),
        "available_credit_cents": 1750,
        "currency": "USD",
    }
    before = snapshot(db)
    response = client.get(f"/game-credits/balance?user_id={other.id}", headers=headers)
    assert response.status_code == 403
    assert snapshot(db) == before


@pytest.mark.page("F12", 3)
def test_profile_details_persist_only_for_the_authenticated_account(
    db, client, firebase
):
    user, other = player(db), player(db)
    other_before = (other.first_name, other.phone, other.home_city)
    values = {
        "first_name": "Updated",
        "last_name": "Player",
        "phone": "+13125550123",
        "home_city": "Evanston",
        "home_state": "IL",
    }
    headers = firebase.sign_in(user)
    response = client.patch("/users/me", headers=headers, json=values)
    assert response.status_code == 200
    db.expire_all()
    for key, value in values.items():
        assert getattr(user, key) == value
    assert (other.first_name, other.phone, other.home_city) == other_before
    assert {
        key: client.get("/users/me", headers=headers).json()[key] for key in values
    } == values


@pytest.mark.page("F12", 3)
def test_location_preferences_persist_only_for_the_authenticated_account(
    db, client, firebase
):
    user, other = player(db), player(db)
    save(db, UserSettings(user_id=user.id, email_notifications_enabled=True))
    saved_other = save(db, UserSettings(user_id=other.id, selected_city="Other City"))
    headers = firebase.sign_in(user)
    response = client.patch(
        "/user-settings/me",
        headers=headers,
        json={"selected_city": "Evanston", "selected_state": "IL"},
    )
    assert response.status_code == 200
    db.expire_all()
    settings = db.get(UserSettings, user.id)
    assert (settings.selected_city, settings.selected_state) == ("Evanston", "IL")
    assert settings.email_notifications_enabled is True
    assert saved_other.selected_city == "Other City"
    assert (
        client.get("/user-settings/me", headers=headers).json()["selected_city"]
        == "Evanston"
    )


@pytest.mark.page("F12", 4)
@pytest.mark.parametrize("enabled", [False, True])
def test_notification_preference_persists_without_other_changes(
    db, client, firebase, enabled
):
    user, other = player(db), player(db)
    save(
        db,
        UserSettings(
            user_id=user.id,
            email_notifications_enabled=not enabled,
            marketing_opt_in=True,
            selected_city="Chicago",
        ),
    )
    other_settings = save(
        db, UserSettings(user_id=other.id, email_notifications_enabled=not enabled)
    )
    headers = firebase.sign_in(user)
    response = client.patch(
        "/user-settings/me",
        headers=headers,
        json={"email_notifications_enabled": enabled},
    )
    assert response.status_code == 200
    db.expire_all()
    settings = db.get(UserSettings, user.id)
    assert settings.email_notifications_enabled is enabled
    assert settings.marketing_opt_in is True and settings.selected_city == "Chicago"
    assert other_settings.email_notifications_enabled is not enabled
    assert (
        client.get("/user-settings/me", headers=headers).json()[
            "email_notifications_enabled"
        ]
        is enabled
    )


@pytest.mark.page("F12", 4, 10)
def test_missing_settings_can_be_saved_with_defaults(db, client, firebase):
    user = player(db)
    assert db.get(UserSettings, user.id) is None
    response = client.patch(
        "/user-settings/me",
        headers=firebase.sign_in(user),
        json={"email_notifications_enabled": True},
    )
    assert response.status_code == 200
    db.expire_all()
    settings = db.get(UserSettings, user.id)
    assert settings.email_notifications_enabled is True
    assert (
        settings.marketing_opt_in is False
        and settings.location_permission_status == "unknown"
    )
    assert len(list(db.scalars(select(UserSettings)))) == 1
