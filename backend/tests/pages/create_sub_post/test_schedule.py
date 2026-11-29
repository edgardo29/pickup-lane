"""F21 when a Need a Sub post can start, and the date it is filed under.

The clock is frozen at noon on 2026-06-15 in Chicago (UTC-5 in June).
"""

import uuid
from datetime import date, timedelta

import pytest

from backend.models import SubPost

from .conftest import chicago_time, make_owner, post_request, posting_state, publish


def published_post(db, response):
    assert response.status_code == 201, response.text
    return db.get(SubPost, uuid.UUID(response.json()["id"]))


@pytest.mark.page("F21", 6)
@pytest.mark.parametrize("start_offset", [timedelta(hours=-1), timedelta(0)])
def test_a_start_in_the_past_or_now_is_not_published(
    clock, db, client, firebase, start_offset
):
    owner = make_owner(db)
    before = posting_state(db)

    response = publish(client, firebase, owner, post_request(clock.now + start_offset))

    assert response.status_code == 400
    assert response.json()["detail"] == "starts_at must be in the future."
    assert posting_state(db) == before


@pytest.mark.page("F21", 14)
def test_a_start_at_the_end_of_the_14th_local_day_ahead_publishes(
    clock, db, client, firebase
):
    owner = make_owner(db)
    # 11:59 PM on June 29 in Chicago: past 14 × 24 hours from now, but still
    # on the 14th calendar day ahead.
    starts_at = chicago_time(date(2026, 6, 29), 23, 59)

    post = published_post(
        db,
        publish(
            client,
            firebase,
            owner,
            post_request(
                starts_at, ends_at=(starts_at + timedelta(hours=1)).isoformat()
            ),
        ),
    )

    assert (post.starts_at, post.starts_on_local) == (starts_at, date(2026, 6, 29))


@pytest.mark.page("F21", 14)
def test_a_start_at_the_beginning_of_the_15th_local_day_ahead_is_refused(
    clock, db, client, firebase
):
    owner = make_owner(db)
    before = posting_state(db)

    # 12:00 AM on June 30 in Chicago, the first moment of the 15th day ahead.
    response = publish(
        client, firebase, owner, post_request(chicago_time(date(2026, 6, 30), 0))
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Need a Sub posts can be scheduled up to 14 days in advance."
    )
    assert posting_state(db) == before


@pytest.mark.page("F21", 6)
@pytest.mark.parametrize("end_offset", [timedelta(0), timedelta(hours=-1)])
def test_an_end_at_or_before_the_start_is_not_published(
    clock, db, client, firebase, end_offset
):
    owner = make_owner(db)
    starts_at = chicago_time(date(2026, 6, 18), 19)
    before = posting_state(db)

    response = publish(
        client,
        firebase,
        owner,
        post_request(starts_at, ends_at=(starts_at + end_offset).isoformat()),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "ends_at must be greater than starts_at."
    assert posting_state(db) == before


@pytest.mark.page("F21", 13)
def test_a_late_evening_chicago_start_is_filed_under_its_chicago_date(
    clock, db, client, firebase
):
    owner = make_owner(db)
    # 11:30 PM on June 20 in Chicago is already June 21 in UTC.
    starts_at = chicago_time(date(2026, 6, 20), 23, 30)

    post = published_post(
        db,
        publish(
            client,
            firebase,
            owner,
            post_request(
                starts_at, ends_at=(starts_at + timedelta(minutes=25)).isoformat()
            ),
        ),
    )

    assert starts_at.date() == date(2026, 6, 21)
    assert post.starts_on_local == date(2026, 6, 20)


@pytest.mark.page("F21", 6)
def test_a_request_with_an_unknown_time_zone_is_not_published(
    clock, db, client, firebase
):
    owner = make_owner(db)
    before = posting_state(db)

    response = publish(
        client,
        firebase,
        owner,
        post_request(chicago_time(date(2026, 6, 18), 19), timezone="Mars/Olympus"),
    )

    assert response.status_code == 422
    assert posting_state(db) == before
