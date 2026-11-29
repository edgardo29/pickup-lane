"""F06 rejects invalid profile values before saving anything."""

from datetime import datetime

import pytest

from backend.tests.factories import make_user
from backend.tests.pages.finish_profile.conftest import accounts


def rejected(db, client, firebase, data):
    user = make_user(db, first_name=None, last_name=None)
    before = accounts(db)
    response = client.patch("/users/me", headers=firebase.sign_in(user), json=data)
    assert response.status_code == 422, response.text
    assert response.json()["detail"]
    db.expire_all()
    assert accounts(db) == before


@pytest.mark.page("F06", 5)
@pytest.mark.parametrize("field", ["first_name", "last_name"])
@pytest.mark.parametrize("value", ["", "   ", None, "x" * 101])
def test_invalid_submitted_names_leave_the_profile_unchanged(
    db, client, firebase, field, value
):
    rejected(
        db,
        client,
        firebase,
        {
            "first_name": "Jordan",
            "last_name": "Player",
            "date_of_birth": "1990-01-01",
            field: value,
        },
    )


@pytest.mark.page("F06", 5)
@pytest.mark.parametrize("birthday", [None, "2000-02-31", "not-a-date"])
def test_invalid_birthdays_leave_the_profile_unchanged(db, client, firebase, birthday):
    rejected(db, client, firebase, {"date_of_birth": birthday})


@pytest.mark.page("F06", 5)
def test_future_birthday_leaves_the_profile_unchanged(clock, db, client, firebase):
    rejected(db, client, firebase, {"date_of_birth": "2027-01-01"})


@pytest.mark.page("F06", 5, 6)
@pytest.mark.parametrize(
    "moment,birthday",
    [
        ("2026-06-16T04:59:59+00:00", "2008-06-16"),
        ("2026-03-01T05:59:59+00:00", "2008-02-29"),
    ],
)
def test_chicago_underage_boundary_leaves_the_profile_unchanged(
    clock, db, client, firebase, moment, birthday
):
    clock.move_to(datetime.fromisoformat(moment))
    rejected(db, client, firebase, {"date_of_birth": birthday})


@pytest.mark.page("F06", 6)
@pytest.mark.parametrize(
    "moment,birthday",
    [
        ("2026-06-16T05:00:00+00:00", "2008-06-16"),
        ("2026-03-01T06:00:00+00:00", "2008-02-29"),
    ],
)
def test_chicago_eighteenth_birthday_is_saved(
    clock, db, client, firebase, moment, birthday
):
    clock.move_to(datetime.fromisoformat(moment))
    user = make_user(db, first_name=None, last_name=None)
    response = client.patch(
        "/users/me",
        headers=firebase.sign_in(user),
        json={"first_name": "Jordan", "last_name": "Player", "date_of_birth": birthday},
    )
    assert response.status_code == 200
    assert response.json()["date_of_birth"] == birthday
    db.expire_all()
    assert user.date_of_birth.isoformat() == birthday
