"""F28 search and date (Section 3.2).

Each search test adds a matching game in Active, another Active game that does
not match, and a matching game in Completed, so it proves the search finds the
right games in the current tab only. Titles are "<venue> <format>", as Create
and Edit Official Game generate them.
"""

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import pytest

from backend.tests.factories import make_venue

CHICAGO = ZoneInfo("America/Chicago")


def ids(body):
    return [card["id"] for card in body["games"]]


@pytest.mark.page("F28", 3)
def test_a_title_search_returns_matching_games_in_the_current_tab(
    now, official_game, ended_game, official_games
):
    # Only the title holds the format, so "5v5" matches nothing else.
    match = official_game(starts_at=now + timedelta(days=1), format_label="5v5")
    official_game(starts_at=now + timedelta(days=2), format_label="7v7")
    ended_game("completed", starts_at=now - timedelta(days=1), format_label="5v5")

    assert ids(official_games(search="5v5")) == [str(match.id)]


@pytest.mark.page("F28", 3)
def test_a_venue_search_returns_matching_games_in_the_current_tab(
    db, now, official_game, ended_game, official_games
):
    lakeside = make_venue(db, name="Lakeside Arena")
    match = official_game(starts_at=now + timedelta(days=1), venue=lakeside)
    official_game(starts_at=now + timedelta(days=2))
    ended_game("completed", starts_at=now - timedelta(days=1), venue=lakeside)

    assert ids(official_games(search="lakeside")) == [str(match.id)]


@pytest.mark.page("F28", 3)
def test_a_city_search_returns_matching_games_in_the_current_tab(
    db, now, official_game, ended_game, official_games
):
    evanston = make_venue(db, name="North Field", city="Evanston")
    match = official_game(starts_at=now + timedelta(days=1), venue=evanston)
    official_game(starts_at=now + timedelta(days=2))
    ended_game("completed", starts_at=now - timedelta(days=1), venue=evanston)

    assert ids(official_games(search="evans")) == [str(match.id)]


@pytest.mark.page("F28", 3)
def test_part_of_a_state_name_returns_the_games_in_that_state_in_the_current_tab(
    db, now, official_game, ended_game, official_games
):
    madison = make_venue(db, name="Capitol Field", city="Madison", state="WI")
    match = official_game(starts_at=now + timedelta(days=1), venue=madison)
    official_game(starts_at=now + timedelta(days=2))
    ended_game("completed", starts_at=now - timedelta(days=1), venue=madison)

    assert ids(official_games(search="wiscon")) == [str(match.id)]


@pytest.mark.page("F28", 4)
def test_a_date_returns_only_games_on_that_local_game_date(
    now, official_game, official_games
):
    # Ten days ahead, within the 30 days Create Official Game allows. The
    # 11:30 PM game in Chicago is already the next day in UTC.
    day = now.astimezone(CHICAGO).date() + timedelta(days=10)

    def at(on, hour, minute=0):
        return datetime.combine(on, time(hour, minute), tzinfo=CHICAGO)

    evening = official_game(starts_at=at(day, 18))
    late = official_game(starts_at=at(day, 23, 30))
    official_game(starts_at=at(day + timedelta(days=1), 18))
    official_game(starts_at=at(day - timedelta(days=1), 18))

    assert ids(official_games(starts_on=day.isoformat())) == [
        str(evening.id),
        str(late.id),
    ]


@pytest.mark.page("F28", 9)
@pytest.mark.parametrize(
    "params_for",
    [
        lambda today: {"search": "no such game"},
        # Twenty days ahead, within the 30 days Create Official Game allows;
        # every game below is in the next two days.
        lambda today: {"starts_on": (today + timedelta(days=20)).isoformat()},
    ],
    ids=["search", "date"],
)
def test_a_search_or_date_with_no_matches_returns_no_games_and_no_next_batch(
    now, official_game, official_games, params_for
):
    # More than one batch, so ignoring the search or date would also give a
    # next batch.
    for hour in range(25):
        official_game(starts_at=now + timedelta(days=1, hours=hour))

    body = official_games(**params_for(now.astimezone(CHICAGO).date()))

    assert body["games"] == []
    assert body["has_more"] is False
    assert body["next_cursor"] is None
