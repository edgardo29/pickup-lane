"""F28 lifecycle tabs and their order (Sections 3.1 and 4.2).

Each test adds one official game in every tab, then two more games in the tab
it checks, so it proves the tab holds only its own games, in order.
"""

from datetime import timedelta

import pytest


def ids(body):
    return [card["id"] for card in body["games"]]


@pytest.fixture
def one_game_in_each_tab(now, stripe, checkout, official_game, ended_game, cancel):
    """One official game in each tab: Active, Full, Completed, Cancelled,
    Expired, and Removed."""

    def create():
        games = {
            "active": official_game(starts_at=now + timedelta(days=5)),
            "full": official_game(
                starts_at=now + timedelta(days=5), total_spots=6, format_label="3v3"
            ),
            "completed": ended_game("completed", starts_at=now - timedelta(days=5)),
            "cancelled": official_game(starts_at=now + timedelta(days=5)),
            "expired": ended_game("expired", starts_at=now - timedelta(days=5)),
            "removed": ended_game("removed", starts_at=now - timedelta(days=5)),
        }
        stripe.confirm_status = "succeeded"
        checkout(games["full"], guest_count=2)
        checkout(games["full"], guest_count=2)
        cancel(games["cancelled"])
        return games

    return create


@pytest.mark.page("F28", 1)
def test_active_lists_only_active_official_games_with_open_spots_soonest_first(
    now, one_game_in_each_tab, official_game, official_games
):
    others = one_game_in_each_tab()
    later = official_game(starts_at=now + timedelta(days=3))
    soonest = official_game(starts_at=now + timedelta(days=1))

    assert ids(official_games()) == [
        str(soonest.id),
        str(later.id),
        str(others["active"].id),
    ]


@pytest.mark.page("F28", 2)
def test_full_lists_only_active_official_games_at_capacity_soonest_first(
    now,
    clock,
    db,
    stripe,
    checkout,
    one_game_in_each_tab,
    official_game,
    official_games,
):
    others = one_game_in_each_tab()
    later = official_game(
        starts_at=now + timedelta(days=3), total_spots=6, format_label="3v3"
    )
    soonest = official_game(
        starts_at=now + timedelta(days=1), total_spots=6, format_label="3v3"
    )
    # A game that filled up, was played, and completed: every spot stays booked.
    played = official_game(
        starts_at=now + timedelta(hours=1), total_spots=6, format_label="3v3"
    )
    stripe.confirm_status = "succeeded"
    for game in (later, soonest, played):
        checkout(game, guest_count=2)
        checkout(game, guest_count=2)
    clock.move_to(now + timedelta(hours=3))
    played.game_status = "completed"
    played.completed_at = played.ends_at
    db.flush()

    body = official_games(view="full")

    assert ids(body) == [str(soonest.id), str(later.id), str(others["full"].id)]
    assert [card["booked_spots"] for card in body["games"]] == [6, 6, 6]


@pytest.mark.page("F28", 2)
def test_completed_lists_only_completed_games_most_recent_first(
    now, one_game_in_each_tab, ended_game, official_games
):
    others = one_game_in_each_tab()
    oldest = ended_game("completed", starts_at=now - timedelta(days=9))
    recent = ended_game("completed", starts_at=now - timedelta(days=1))

    assert ids(official_games(view="completed")) == [
        str(recent.id),
        str(others["completed"].id),
        str(oldest.id),
    ]


@pytest.mark.page("F28", 2)
def test_cancelled_lists_only_cancelled_games_most_recent_first(
    now, one_game_in_each_tab, official_game, cancel, official_games
):
    others = one_game_in_each_tab()
    soonest = official_game(starts_at=now + timedelta(days=1))
    latest = official_game(starts_at=now + timedelta(days=9))
    cancel(soonest)
    cancel(latest)

    assert ids(official_games(view="cancelled")) == [
        str(latest.id),
        str(others["cancelled"].id),
        str(soonest.id),
    ]


@pytest.mark.page("F28", 2)
def test_expired_lists_only_expired_games_most_recent_first(
    now, one_game_in_each_tab, ended_game, official_games
):
    others = one_game_in_each_tab()
    oldest = ended_game("expired", starts_at=now - timedelta(days=9))
    recent = ended_game("expired", starts_at=now - timedelta(days=1))

    assert ids(official_games(view="expired")) == [
        str(recent.id),
        str(others["expired"].id),
        str(oldest.id),
    ]


@pytest.mark.page("F28", 2)
def test_removed_lists_only_removed_games_most_recent_first(
    now, one_game_in_each_tab, ended_game, official_games
):
    others = one_game_in_each_tab()
    oldest = ended_game("removed", starts_at=now - timedelta(days=9))
    recent = ended_game("removed", starts_at=now - timedelta(days=1))

    assert ids(official_games(view="removed")) == [
        str(recent.id),
        str(others["removed"].id),
        str(oldest.id),
    ]
