"""F12 profile validation preserves the original account after refusal."""

from datetime import datetime

import pytest

from backend.tests.pages.profile.conftest import player, snapshot


@pytest.mark.page("F12", 12)
@pytest.mark.parametrize(
    "field,value",
    [
        ("first_name", ""),
        ("first_name", "   "),
        ("first_name", None),
        ("first_name", "x" * 101),
        ("last_name", ""),
        ("last_name", "   "),
        ("last_name", None),
        ("last_name", "x" * 101),
        ("phone", "x" * 31),
        ("home_city", "x" * 121),
        ("home_state", "x" * 121),
    ],
)
def test_invalid_profile_fields_change_nothing(db, client, firebase, field, value):
    user = player(db)
    headers = firebase.sign_in(user)
    before = snapshot(db)
    response = client.patch("/users/me", headers=headers, json={field: value})
    assert response.status_code == 422
    assert response.json()["detail"]
    assert snapshot(db) == before


@pytest.mark.page("F12", 17)
@pytest.mark.parametrize(
    "moment,birthday",
    [
        ("2026-06-16T04:59:59+00:00", "2008-06-16"),
        ("2026-03-01T05:59:59+00:00", "2008-02-29"),
    ],
)
def test_underage_profile_birthday_preserves_the_original(
    clock, db, client, firebase, moment, birthday
):
    clock.move_to(datetime.fromisoformat(moment))
    user = player(db)
    headers = firebase.sign_in(user)
    before = snapshot(db)
    response = client.patch(
        "/users/me", headers=headers, json={"date_of_birth": birthday}
    )
    assert response.status_code == 422
    assert (
        response.json()["detail"]
        == "You must be at least 18 years old to use Pickup Lane."
    )
    assert snapshot(db) == before


@pytest.mark.page("F12", 17)
@pytest.mark.parametrize(
    "moment,birthday",
    [
        ("2026-06-16T05:00:00+00:00", "2008-06-16"),
        ("2026-03-01T06:00:00+00:00", "2008-02-29"),
    ],
)
def test_exact_eighteenth_birthday_is_saved(
    clock, db, client, firebase, moment, birthday
):
    clock.move_to(datetime.fromisoformat(moment))
    user = player(db)
    other = player(db)
    original = other.date_of_birth
    response = client.patch(
        "/users/me", headers=firebase.sign_in(user), json={"date_of_birth": birthday}
    )
    assert response.status_code == 200
    assert response.json()["date_of_birth"] == birthday
    db.expire_all()
    assert user.date_of_birth.isoformat() == birthday
    assert other.date_of_birth == original


@pytest.mark.page("F12", 9)
@pytest.mark.parametrize(
    "method,path,body",
    [
        ("GET", "/users/me", None),
        ("GET", "/user-settings/me", None),
        ("GET", "/user-stats/me", None),
        ("GET", "/game-credits/balance", None),
        ("GET", "/user-payment-methods", None),
        ("PATCH", "/users/me", {"first_name": "Changed"}),
        ("PATCH", "/user-settings/me", {"email_notifications_enabled": True}),
        ("DELETE", "/auth/account", {"confirmation": "delete"}),
    ],
)
def test_profile_requests_need_sign_in(db, client, firebase, method, path, body):
    firebase.sign_in(player(db))
    before = snapshot(db)
    response = client.request(method, path, **({"json": body} if body else {}))
    assert response.status_code == 401
    assert snapshot(db) == before
