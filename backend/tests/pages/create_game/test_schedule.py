"""F14 when a community game may be scheduled."""

import uuid
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from backend.models import Game

from .conftest import game_request, make_host, publish, publishing_state

CHICAGO = ZoneInfo("America/Chicago")


@pytest.mark.page("F14", 7)
def test_a_start_in_the_past_is_not_published(clock, db, client, firebase):
    host = make_host(db)
    before = publishing_state(db)

    response = publish(
        client, firebase, host, game_request(clock.now - timedelta(minutes=1))
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Game start time must be in the future."
    assert publishing_state(db) == before


@pytest.mark.page("F14", 7)
@pytest.mark.parametrize("end_after_start", [timedelta(0), -timedelta(minutes=30)])
def test_an_end_at_or_before_the_start_is_not_published(
    clock, db, client, firebase, end_after_start
):
    host = make_host(db)
    starts_at = clock.now + timedelta(days=3)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        game_request(starts_at, ends_at=(starts_at + end_after_start).isoformat()),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "ends_at must be greater than starts_at."
    assert publishing_state(db) == before


@pytest.mark.page("F14", 13)
def test_a_start_late_on_the_21st_local_day_ahead_publishes(
    clock, db, client, firebase
):
    host = make_host(db)
    today = clock.now.astimezone(CHICAGO).date()
    last_day = today + timedelta(days=21)
    starts_at = datetime(
        last_day.year, last_day.month, last_day.day, 22, 0, tzinfo=CHICAGO
    )

    response = publish(client, firebase, host, game_request(starts_at))

    assert response.status_code == 201, response.text
    game = db.get(Game, uuid.UUID(response.json()["game"]["id"]))
    assert (game.starts_at, game.starts_on_local) == (starts_at, last_day)


@pytest.mark.page("F14", 13)
def test_a_start_early_on_the_22nd_local_day_ahead_is_refused(
    clock, db, client, firebase
):
    host = make_host(db)
    today = clock.now.astimezone(CHICAGO).date()
    too_far = today + timedelta(days=22)
    starts_at = datetime(
        too_far.year, too_far.month, too_far.day, 0, 30, tzinfo=CHICAGO
    )
    before = publishing_state(db)

    response = publish(client, firebase, host, game_request(starts_at))

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Community games can start no more than 21 days ahead."
    )
    assert publishing_state(db) == before
