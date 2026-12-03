"""F29 schedule, capacity, and price rules the backend enforces (Section 4.2)."""

from datetime import UTC, date, datetime, timedelta

import pytest
from sqlalchemy import func, select

from backend.models import Game, Venue
from backend.tests.pages.create_official_game.conftest import game_request, local_start


def count(db, model):
    return db.scalar(select(func.count(model.id)))


def assert_nothing_created(db, before):
    assert (count(db, Game), count(db, Venue)) == before


@pytest.mark.page("F29", 8)
def test_a_past_start_is_rejected(db, now, create_game):
    before = (count(db, Game), count(db, Venue))

    response = create_game(game_request(starts_at=now - timedelta(minutes=1)))

    assert response.status_code == 400, response.text
    assert response.json()["detail"] == "Game start time must be in the future."
    assert_nothing_created(db, before)


@pytest.mark.page("F29", 8)
@pytest.mark.parametrize(
    "end_offset", [timedelta(hours=-1), timedelta(0)], ids=["before", "same_time"]
)
def test_an_end_that_is_not_after_the_start_is_rejected(
    db, now, create_game, end_offset
):
    starts_at = now + timedelta(days=5)
    before = (count(db, Game), count(db, Venue))

    response = create_game(
        game_request(starts_at=starts_at, ends_at=(starts_at + end_offset).isoformat())
    )

    assert response.status_code == 400, response.text
    assert response.json()["detail"] == "ends_at must be greater than starts_at."
    assert_nothing_created(db, before)


@pytest.mark.page("F29", 9)
@pytest.mark.parametrize(
    ("format_label", "total_spots", "status_code"),
    [("7v7", 13, 400), ("3v3", 5, 422), ("11v11", 100, 422)],
    ids=["fewer_than_7v7_needs", "fewer_than_six", "more_than_99"],
)
def test_total_spots_that_do_not_fit_the_format_are_rejected(
    db, now, create_game, format_label, total_spots, status_code
):
    before = (count(db, Game), count(db, Venue))

    response = create_game(
        game_request(
            starts_at=now + timedelta(days=5),
            format_label=format_label,
            total_spots=total_spots,
        )
    )

    assert response.status_code == status_code, response.text
    assert_nothing_created(db, before)


@pytest.mark.page("F29", 9)
def test_a_negative_price_is_rejected(db, now, create_game):
    before = (count(db, Game), count(db, Venue))

    response = create_game(
        game_request(starts_at=now + timedelta(days=5), price_per_player_cents=-100)
    )

    assert response.status_code == 422, response.text
    assert_nothing_created(db, before)


# 9:30 PM in Chicago on June 15 is already June 16 in UTC, so the game's own
# calendar and UTC count the 30 days from different days.
LATE_EVENING_IN_CHICAGO = datetime(2026, 6, 16, 2, 30, tzinfo=UTC)


@pytest.mark.page("F29", 15)
def test_a_start_exactly_30_days_ahead_in_the_games_calendar_is_created(
    db, clock, create_game
):
    clock.move_to(LATE_EVENING_IN_CHICAGO)

    response = create_game(game_request(starts_at=local_start(date(2026, 7, 15))))

    assert response.status_code == 201, response.text
    game = db.get(Game, response.json()["game"]["id"])
    assert game.starts_on_local == date(2026, 7, 15)


@pytest.mark.page("F29", 15)
def test_a_start_31_days_ahead_in_the_games_calendar_is_rejected(
    db, clock, create_game
):
    clock.move_to(LATE_EVENING_IN_CHICAGO)
    starts_at = local_start(date(2026, 7, 16))
    # Fewer than 31 days ahead in UTC, yet 31 days ahead in Chicago.
    assert starts_at - LATE_EVENING_IN_CHICAGO < timedelta(days=31)
    before = (count(db, Game), count(db, Venue))

    response = create_game(game_request(starts_at=starts_at))

    assert response.status_code == 400, response.text
    assert response.json()["detail"] == (
        "Official games can start no more than 30 days ahead."
    )
    assert_nothing_created(db, before)
